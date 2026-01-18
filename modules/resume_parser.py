"""Resume Parser Module"""
import re
import uuid
from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class ParsedResume:
    id: str
    original_latex: str
    extracted_text: str
    sections: Dict[str, str]
    bullets: List[str]
    keywords: List[str]
    template_type: str


class LaTeXParseError(Exception):
    pass


class ValidationResult:
    def __init__(
        self,
        is_valid: bool,
        errors: List[str],
        warnings: List[str],
        suggestions: List[str],
    ):
        self.is_valid = is_valid
        self.errors = errors
        self.warnings = warnings
        self.suggestions = suggestions
        self.has_required_sections = (
            len([w for w in warnings if "section" in w.lower()]) == 0
        )


def parse_latex_resume(latex_code: str) -> ParsedResume:
    if not latex_code or not latex_code.strip():
        raise LaTeXParseError("Empty LaTeX code provided")
    
    # Also check for strings that are only escaped whitespace
    cleaned = latex_code.strip()
    if cleaned in ['\\n', '\\t', '\\r', '\\n\\t', '\\t\\n', '\\r\\n']:
        raise LaTeXParseError("Empty LaTeX code provided")

    validation = validate_latex_syntax(latex_code)
    if not validation.is_valid:
        error_msg = "LaTeX validation failed:\n"
        for error in validation.errors:
            error_msg += f"  • {error}\n"
        if validation.suggestions:
            error_msg += "\nSuggestions:\n"
            for suggestion in validation.suggestions:
                error_msg += f"  • {suggestion}\n"
        raise LaTeXParseError(error_msg.strip())

    sections = extract_sections(latex_code)
    extracted_text = _extract_all_text(latex_code)
    bullets = _extract_bullets(latex_code)
    keywords = _extract_keywords(extracted_text)
    template_type = _detect_template_type(latex_code)

    return ParsedResume(
        id=str(uuid.uuid4()),
        original_latex=latex_code,
        extracted_text=extracted_text,
        sections=sections,
        bullets=bullets,
        keywords=keywords,
        template_type=template_type,
    )


def validate_latex_syntax(latex_code: str) -> ValidationResult:
    errors = []
    warnings = []
    suggestions = []

    if not latex_code or not latex_code.strip():
        errors.append("Empty LaTeX code provided")
        suggestions.append("Please paste your LaTeX resume code")
        return ValidationResult(False, errors, warnings, suggestions)

    if not re.search(r"\\documentclass", latex_code):
        errors.append("Missing \\documentclass declaration")
        suggestions.append(
            "Add \\documentclass{article} or similar at the beginning of your document"
        )

    if not re.search(r"\\begin\{document\}", latex_code):
        errors.append("Missing \\begin{document}")
        suggestions.append("Add \\begin{document} after your preamble")

    if not re.search(r"\\end\{document\}", latex_code):
        errors.append("Missing \\end{document}")
        suggestions.append("Add \\end{document} at the end of your document")

    open_braces = latex_code.count("{")
    close_braces = latex_code.count("}")
    if open_braces != close_braces:
        errors.append(
            f"Unbalanced braces: {open_braces} opening, {close_braces} closing"
        )
        if open_braces > close_braces:
            suggestions.append(
                f"Add {open_braces - close_braces} closing brace(s) '}}' to balance your LaTeX commands"
            )
        else:
            suggestions.append(
                f"Remove {close_braces - open_braces} extra closing brace(s) '}}' from your document"
            )

    unclosed_sections = re.findall(r"\\section\{[^}]*$", latex_code, re.MULTILINE)
    if unclosed_sections:
        errors.append("Unclosed section command found")
        suggestions.append(
            "Close your section commands with '}' - check sections that may be missing closing braces"
        )

    begin_matches = re.findall(r"\\begin\{([^}]+)\}", latex_code)
    end_matches = re.findall(r"\\end\{([^}]+)\}", latex_code)

    for env in set(begin_matches):
        if begin_matches.count(env) != end_matches.count(env):
            errors.append(
                f"Unmatched {env} environment: {begin_matches.count(env)} \\begin{{{env}}} "
                f"but {end_matches.count(env)} \\end{{{env}}}"
            )
            suggestions.append(
                f"Make sure every \\begin{{{env}}} has a matching \\end{{{env}}}"
            )

    if not re.search(
        r"\\(?:cv)?section\*?\{[^}]*(experience|work|employment)",
        latex_code,
        re.IGNORECASE,
    ):
        warnings.append("No experience/work section found")

    if not re.search(
        r"\\(?:cv)?section\*?\{[^}]*education", latex_code, re.IGNORECASE
    ):
        warnings.append("No education section found")

    if not re.search(
        r"\\(?:cv)?section\*?\{[^}]*(skills|technical)", latex_code, re.IGNORECASE
    ):
        warnings.append("No skills section found")

    if latex_code.count("\\item") == 0 and latex_code.count("\\resumeItem") == 0:
        warnings.append("No bullet points found")

    return ValidationResult(len(errors) == 0, errors, warnings, suggestions)


def extract_sections(latex_code: str) -> Dict[str, str]:
    sections = {}
    
    # Section patterns for different templates
    section_patterns = {
        'experience': [
            r'\\section\*?\{[^}]*(?:experience|work|employment)[^}]*\}(.*?)(?=\\section|\Z)',
            r'\\cvsection\{[^}]*(?:experience|work|employment)[^}]*\}(.*?)(?=\\cvsection|\Z)',
            r'\\resumeSection\{[^}]*(?:experience|work|employment)[^}]*\}(.*?)(?=\\resumeSection|\Z)'
        ],
        'skills': [
            r'\\section\*?\{[^}]*(?:skills|technical|competencies)[^}]*\}(.*?)(?=\\section|\Z)',
            r'\\cvsection\{[^}]*(?:skills|technical|competencies)[^}]*\}(.*?)(?=\\cvsection|\Z)',
            r'\\resumeSection\{[^}]*(?:skills|technical|competencies)[^}]*\}(.*?)(?=\\resumeSection|\Z)'
        ],
        'education': [
            r'\\section\*?\{[^}]*(?:education|academic)[^}]*\}(.*?)(?=\\section|\Z)',
            r'\\cvsection\{[^}]*(?:education|academic)[^}]*\}(.*?)(?=\\cvsection|\Z)',
            r'\\resumeSection\{[^}]*(?:education|academic)[^}]*\}(.*?)(?=\\resumeSection|\Z)'
        ],
        'summary': [
            r'\\section\*?\{[^}]*(?:summary|objective|profile)[^}]*\}(.*?)(?=\\section|\Z)',
            r'\\cvsection\{[^}]*(?:summary|objective|profile)[^}]*\}(.*?)(?=\\cvsection|\Z)',
            r'\\resumeSection\{[^}]*(?:summary|objective|profile)[^}]*\}(.*?)(?=\\resumeSection|\Z)'
        ],
        'projects': [
            r'\\section\*?\{[^}]*(?:projects|portfolio)[^}]*\}(.*?)(?=\\section|\Z)',
            r'\\cvsection\{[^}]*(?:projects|portfolio)[^}]*\}(.*?)(?=\\cvsection|\Z)',
            r'\\resumeSection\{[^}]*(?:projects|portfolio)[^}]*\}(.*?)(?=\\resumeSection|\Z)'
        ]
    }
    
    for section_name, patterns in section_patterns.items():
        for pattern in patterns:
            match = re.search(pattern, latex_code, re.IGNORECASE | re.DOTALL)
            if match:
                content = match.group(1).strip()
                content = _clean_latex_content(content)
                sections[section_name] = content
                break
    
    return sections


def _extract_all_text(latex_code: str) -> str:
    text = re.sub(r"%.*$", "", latex_code, flags=re.MULTILINE)
    text = re.sub(r"\\[a-zA-Z]+\*?\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text)
    text = re.sub(r"[{}\\]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _extract_bullets(latex_code: str) -> List[str]:
    bullets = []
    
    bullet_patterns = [
        r'\\item\s+([^\\]+)',
        r'\\resumeItem\{([^}]+)\}',
        r'\\cvitem\{[^}]*\}\{([^}]+)\}',
        r'\\bullet\s+([^\n]+)'
    ]
    
    for pattern in bullet_patterns:
        matches = re.findall(pattern, latex_code, re.MULTILINE)
        for match in matches:
            cleaned = _clean_latex_content(match.strip())
            if cleaned and len(cleaned) > 10:
                bullets.append(cleaned)
    
    return bullets


def _extract_keywords(text: str) -> List[str]:
    """Extract keywords from resume text, with special handling for structured skills sections."""
    keywords = set()
    
    # ENHANCED: Extract all readable text first for comprehensive scanning
    all_text = _extract_all_text_comprehensive(text)
    
    # Method 1: Extract from structured skills sections
    # Pattern: \textbf{Category:} skill1, skill2, skill3
    skills_pattern = r'\\textbf\{[^}]*:\}\s*([^\\]+)'
    skills_matches = re.findall(skills_pattern, text)
    
    for skills_line in skills_matches:
        # Split by commas and clean up each skill
        skills = [skill.strip() for skill in skills_line.split(',')]
        for skill in skills:
            # Clean up LaTeX artifacts and extract meaningful terms
            clean_skill = re.sub(r'[{}\\&]', '', skill).strip()
            if clean_skill and len(clean_skill) > 2:
                keywords.add(clean_skill)
    
    # Method 2: Extract from itemize environments (bullet points)
    itemize_pattern = r'\\item\s+([^\\]+)'
    itemize_matches = re.findall(itemize_pattern, text)
    
    for item_text in itemize_matches:
        # Extract technologies from bullet points
        clean_text = re.sub(r'\\[a-zA-Z]+\*?\{([^}]*)\}', r'\1', item_text)
        clean_text = re.sub(r'\\[a-zA-Z]+\*?', '', clean_text)
        clean_text = re.sub(r'[{}\\&]', '', clean_text).strip()
        
        # Look for comma-separated lists of technologies
        if ':' in clean_text:
            parts = clean_text.split(':', 1)
            if len(parts) > 1:
                tech_list = parts[1]
                techs = [tech.strip() for tech in tech_list.split(',')]
                for tech in techs:
                    if tech and len(tech) > 2:
                        keywords.add(tech)
    
    # Method 3: ENHANCED comprehensive technology detection
    # Comprehensive technology dictionary for robust detection
    technology_terms = {
        # Programming Languages
        'Python': ['python', 'py'],
        'Java': ['java'],
        'JavaScript': ['javascript', 'js', 'ecmascript'],
        'TypeScript': ['typescript', 'ts'],
        'Go': ['golang', 'go'],
        'Rust': ['rust'],
        'C++': ['c++', 'cpp', 'cplusplus'],
        'C#': ['c#', 'csharp', 'c-sharp'],
        'PHP': ['php'],
        'Ruby': ['ruby'],
        'Swift': ['swift'],
        'Kotlin': ['kotlin'],
        'Scala': ['scala'],
        'R': ['r-lang', 'r programming'],
        'Bash': ['bash', 'shell'],
        'SQL': ['sql'],
        
        # Frameworks & Libraries
        'React': ['react', 'reactjs', 'react.js'],
        'Vue': ['vue', 'vuejs', 'vue.js'],
        'Angular': ['angular', 'angularjs'],
        'Node': ['node', 'nodejs', 'node.js'],
        'Express': ['express', 'expressjs'],
        'Django': ['django'],
        'Flask': ['flask'],
        'Spring': ['spring', 'springframework'],
        'Laravel': ['laravel'],
        
        # Cloud & DevOps
        'AWS': ['aws', 'amazon web services'],
        'Azure': ['azure', 'microsoft azure'],
        'GCP': ['gcp', 'google cloud', 'google cloud platform'],
        'Docker': ['docker'],
        'Kubernetes': ['kubernetes', 'k8s'],
        'Terraform': ['terraform'],
        'Ansible': ['ansible'],
        'Jenkins': ['jenkins'],
        'GitLab': ['gitlab'],
        'GitHub': ['github'],
        'ArgoCD': ['argocd', 'argo cd'],
        'Helm': ['helm'],
        'EKS': ['eks'],
        'GKE': ['gke'],
        
        # Databases
        'MySQL': ['mysql'],
        'PostgreSQL': ['postgresql', 'postgres'],
        'MongoDB': ['mongodb', 'mongo'],
        'Redis': ['redis'],
        'Elasticsearch': ['elasticsearch', 'elastic'],
        'BigQuery': ['bigquery'],
        'Snowflake': ['snowflake'],
        
        # Data & Analytics
        'Spark': ['spark', 'apache spark'],
        'PySpark': ['pyspark'],
        'Pandas': ['pandas'],
        'NumPy': ['numpy'],
        'TensorFlow': ['tensorflow'],
        'PyTorch': ['pytorch'],
        'Scikit-learn': ['scikit-learn', 'sklearn'],
        'Tableau': ['tableau'],
        'PowerBI': ['powerbi', 'power bi'],
        'Airflow': ['airflow'],
        'Parquet': ['parquet'],
        
        # Monitoring & Observability
        'Datadog': ['datadog'],
        'Dynatrace': ['dynatrace'],
        'New Relic': ['new relic', 'newrelic'],
        'Prometheus': ['prometheus'],
        'Grafana': ['grafana'],
        
        # Methodologies
        'Agile': ['agile'],
        'Scrum': ['scrum'],
        'DevOps': ['devops'],
        'GitOps': ['gitops'],
        'CI/CD': ['ci/cd', 'cicd', 'continuous integration', 'continuous deployment'],
        'IaC': ['iac', 'infrastructure as code'],
    }
    
    # Scan all text for technology terms (case-insensitive)
    text_lower = all_text.lower()
    for canonical_name, variations in technology_terms.items():
        for variation in variations:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(variation) + r'\b'
            if re.search(pattern, text_lower):
                keywords.add(canonical_name)
                break  # Found one variation, no need to check others
    
    # Method 4: Extract additional patterns from the cleaned text
    tech_patterns = [
        r'\b[A-Z][a-z]*[A-Z][a-zA-Z]*\b',  # CamelCase like JavaScript, BigQuery
        r'\b[A-Z]{2,}\b',  # Acronyms like AWS, GCP, SQL
        r'\b\w+\+\+\b',  # Languages with ++ like C++
        r'\b\w+\.js\b',  # JavaScript frameworks like React.js
    ]
    
    for pattern in tech_patterns:
        matches = re.findall(pattern, all_text)
        for match in matches:
            # Filter out common non-technical words
            if match.lower() not in ['the', 'and', 'for', 'with', 'this', 'that', 'from', 'they', 'have', 'been', 'were', 'said', 'each', 'which', 'their', 'time', 'will', 'about', 'if', 'up', 'out', 'many', 'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like', 'into', 'him', 'has', 'two', 'more', 'very', 'what', 'know', 'just', 'first', 'get', 'over', 'think', 'also', 'your', 'work', 'life', 'only', 'new', 'years', 'way', 'may', 'say']:
                if len(match) > 2:
                    keywords.add(match)
    
    return list(keywords)


def _extract_all_text_comprehensive(latex_text: str) -> str:
    """Extract all readable text from LaTeX, removing commands but keeping content."""
    # Remove comments
    text = re.sub(r'%.*$', '', latex_text, flags=re.MULTILINE)
    
    # Extract content from common LaTeX commands
    text = re.sub(r'\\textbf\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\textit\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\emph\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\section\*?\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\subsection\*?\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\href\{[^}]*\}\{([^}]*)\}', r'\1', text)
    
    # Remove LaTeX commands but keep their content where possible
    text = re.sub(r'\\[a-zA-Z]+\*?\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\[a-zA-Z]+\*?', ' ', text)
    
    # Remove LaTeX artifacts
    text = re.sub(r'[{}\\&$#%^_~]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def _clean_latex_content(content: str) -> str:
    content = re.sub(r"\\[a-zA-Z]+\*?\{([^}]*)\}", r"\1", content)
    content = re.sub(r"\\[a-zA-Z]+\*?", "", content)
    content = re.sub(r"[{}\\&]", "", content)
    return re.sub(r"\s+", " ", content).strip()


def _detect_template_type(latex_code: str) -> str:
    if "\\cvsection" in latex_code:
        return "moderncv"
    if "\\resumeSection" in latex_code:
        return "resume_template"
    if "\\section{" in latex_code:
        return "standard_article"
    return "unknown"

def handle_malformed_input(latex_code: str) -> Dict[str, any]:
    validation = validate_latex_syntax(latex_code)
    
    recovery_info = {
        'can_attempt_parsing': False,
        'partial_content': None,
        'recovery_suggestions': [],
        'validation_result': validation
    }
    
    if validation.is_valid:
        recovery_info['can_attempt_parsing'] = True
        recovery_info['recovery_suggestions'].append("LaTeX syntax is valid - proceeding with parsing")
    elif len(validation.errors) <= 2:
        try:
            partial_text = _extract_all_text(latex_code)
            if partial_text and len(partial_text) > 50:
                recovery_info['partial_content'] = partial_text[:500] + "..." if len(partial_text) > 500 else partial_text
                recovery_info['recovery_suggestions'].append("Partial content extracted despite LaTeX errors")
                recovery_info['can_attempt_parsing'] = True
        except Exception:
            pass
    
    for error in validation.errors:
        if 'documentclass' in error.lower():
            recovery_info['recovery_suggestions'].append("Try adding \\documentclass{article} at the top of your document")
        elif 'begin{document}' in error.lower():
            recovery_info['recovery_suggestions'].append("Add \\begin{document} after your document setup")
        elif 'end{document}' in error.lower():
            recovery_info['recovery_suggestions'].append("Add \\end{document} at the very end of your document")
        elif 'brace' in error.lower():
            recovery_info['recovery_suggestions'].append("Check that all { have matching } throughout your document")
    
    if not recovery_info['recovery_suggestions']:
        recovery_info['recovery_suggestions'].append("Please check your LaTeX syntax and try again")
    
    return recovery_info