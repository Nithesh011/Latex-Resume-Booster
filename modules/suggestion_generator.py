"""
Suggestion Generator Module

Creates specific, actionable recommendations for resume improvement based on
alignment analysis results. Focuses on keyword gaps, bullet enhancement,
and quantification opportunities while ensuring safety.
"""

import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional, Set
from enum import Enum
import logging

from .alignment_engine import AlignmentResult, BulletIssue, SuggestionType
from .job_analysis import JobAnalysis
from .resume_parser import ParsedResume

logger = logging.getLogger(__name__)


@dataclass
class Suggestion:
    """Represents a specific, actionable recommendation for resume improvement."""
    id: str
    type: SuggestionType
    priority: int  # 1=high, 2=medium, 3=low
    title: str
    description: str
    reasoning: str
    before_example: Optional[str]
    after_example: Optional[str]
    section_affected: str
    impact_score: float  # 0.0-1.0 for prioritization


class SuggestionGenerator:
    """Generates specific, actionable suggestions for resume improvement."""
    
    def __init__(self):
        """Initialize the suggestion generator with templates and patterns."""
        # Strong action verbs for bullet enhancement
        self.strong_action_verbs = {
            'achieved', 'built', 'created', 'designed', 'developed', 'engineered',
            'implemented', 'improved', 'increased', 'led', 'managed', 'optimized',
            'reduced', 'resolved', 'streamlined', 'transformed', 'delivered',
            'established', 'launched', 'modernized', 'automated', 'architected',
            'collaborated', 'coordinated', 'facilitated', 'mentored', 'trained',
            'accelerated', 'enhanced', 'executed', 'generated', 'initiated'
        }
        
        # Weak to strong verb mappings
        self.verb_improvements = {
            'worked': ['developed', 'implemented', 'built'],
            'helped': ['assisted', 'supported', 'facilitated'],
            'assisted': ['supported', 'facilitated', 'coordinated'],
            'participated': ['contributed', 'collaborated', 'engaged'],
            'involved': ['engaged', 'participated', 'contributed'],
            'responsible': ['managed', 'led', 'oversaw'],
            'handled': ['managed', 'processed', 'coordinated'],
            'dealt': ['resolved', 'addressed', 'managed'],
            'used': ['utilized', 'leveraged', 'implemented'],
            'familiar': ['experienced', 'proficient', 'skilled'],
            'learned': ['mastered', 'acquired', 'developed'],
            'studied': ['analyzed', 'researched', 'investigated']
        }
        
        # Quantification suggestion templates
        self.quantification_templates = {
            'team_size': "Consider adding team size (e.g., 'Led team of 5 developers')",
            'time_period': "Add timeframe (e.g., 'Completed project in 3 months')",
            'percentage': "Include percentage improvement (e.g., 'Increased efficiency by 25%')",
            'dollar_amount': "Add financial impact (e.g., 'Saved company $50K annually')",
            'user_count': "Specify user/customer numbers (e.g., 'Served 10,000+ users')",
            'project_count': "Quantify projects (e.g., 'Delivered 15+ projects')",
            'performance': "Add performance metrics (e.g., '99.9% uptime', '2x faster')"
        }
        
        # Skill integration templates
        self.skill_integration_templates = {
            'technical_project': "Consider mentioning {skill} in a project context: 'Built web application using {skill}'",
            'problem_solving': "Highlight {skill} in problem-solving: 'Resolved performance issues using {skill}'",
            'collaboration': "Show {skill} in team context: 'Collaborated with team using {skill} for development'",
            'improvement': "Demonstrate {skill} impact: 'Improved system performance by implementing {skill}'",
            'learning': "Show {skill} adoption: 'Adopted {skill} to modernize legacy systems'"
        }
        
        # Protected information patterns split by protection level
        # Hard-protected: MUST NEVER CHANGE
        self.hard_protected_patterns = {
            'dates': [
                r'\b\d{4}\s*[-–]\s*\d{4}\b',  # Date ranges like 2020-2023
                r'\b\d{4}\s*[-–]\s*(?:present|current)\b',  # Date to present
                r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4}\b',  # Month Year
            ],
            'companies': [
                # Known big-tech / common companies (safe whitelist) - match exact company names
                r'\b(?:Google|Microsoft|Apple|Amazon|Meta|Netflix|Tesla|IBM|Oracle|Salesforce|Adobe|Uber|Airbnb)(?:\s+(?:Inc|LLC|Corp))?\b',
                # Generic company names: ONLY 1–2 words before suffix, not preceded by "at"
                r'(?<!at\s)\b[A-Z][a-zA-Z&]+(?:\s+[A-Z][a-zA-Z&]+)?\s+(?:Inc|LLC|Corp|Company|Technologies|Systems|Solutions)\b'
            ],
            'institutions': [
                r'\b[A-Z][a-z]+\s+(?:University|College|Institute|School)\b',
                r'\b(?:University|College|Institute|School)\s+of\s+[A-Z][a-z]+\b',
            ],
            'degrees': [
                r'\b(?:Bachelor|Master|PhD|BS|MS|BA|MA|MBA)\b',
                r'\b(?:Bachelor|Master)\'?s\s+(?:degree\s+)?in\s+[A-Z][a-z]+\b',
            ]
        }
        
        # Soft-protected: CAN CHANGE (for enhancement purposes)
        self.soft_protected_patterns = {
            'titles': [
                r'\b(?:Software|Senior|Lead|Principal|Staff|Junior)\s+(?:Engineer|Developer|Manager|Analyst)\b',
                r'\b(?:Product|Project|Engineering|Technical)\s+Manager\b',
            ]
        }
    
    def generate_suggestions(self, alignment: AlignmentResult, resume: ParsedResume, job: JobAnalysis) -> List[Suggestion]:
        """
        Generate comprehensive suggestions based on alignment analysis.
        
        Args:
            alignment: Alignment analysis results
            resume: Parsed resume data
            job: Job analysis data
            
        Returns:
            List of prioritized suggestions
        """
        try:
            suggestions = []
            
            # Generate missing keyword suggestions
            keyword_suggestions = self._generate_keyword_suggestions(
                alignment.gap_analysis.critical_missing, resume, job
            )
            suggestions.extend(keyword_suggestions)
            
            # Generate bullet enhancement suggestions
            bullet_suggestions = self._generate_bullet_enhancement_suggestions(
                alignment.bullet_quality_issues, resume
            )
            suggestions.extend(bullet_suggestions)
            
            # Generate quantification suggestions
            quantification_suggestions = self._generate_quantification_suggestions(
                resume.bullets, alignment.bullet_quality_issues
            )
            suggestions.extend(quantification_suggestions)
            
            # Generate seniority alignment suggestions
            if alignment.seniority_mismatch:
                seniority_suggestions = self._generate_seniority_suggestions(
                    alignment.seniority_mismatch, resume, job
                )
                suggestions.extend(seniority_suggestions)
            
            # Prioritize suggestions by impact
            prioritized_suggestions = self.prioritize_suggestions(suggestions)
            
            return prioritized_suggestions
            
        except Exception as e:
            logger.error(f"Error generating suggestions: {str(e)}")
            raise ValueError(f"Failed to generate suggestions: {str(e)}")
    
    def _generate_keyword_suggestions(self, missing_keywords: List[str], 
                                    resume: ParsedResume, job: JobAnalysis) -> List[Suggestion]:
        """Generate suggestions for incorporating missing keywords."""
        suggestions = []
        
        # Limit to top 5 most important missing keywords
        top_missing = missing_keywords[:5]
        
        for keyword in top_missing:
            # Determine the best section for this keyword
            target_section = self._determine_target_section(keyword, resume.sections)
            
            # Generate integration approach
            integration_approach = self._suggest_keyword_integration(keyword, target_section)
            
            # Calculate impact score based on keyword importance
            impact_score = self._calculate_keyword_impact(keyword, job.technical_skills, job.soft_skills)
            
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.MISSING_KEYWORD,
                priority=1 if impact_score > 0.7 else 2,
                title=f"Add '{keyword}' to your resume",
                description=f"The job description emphasizes '{keyword}' but it's not prominently featured in your resume.",
                reasoning=f"'{keyword}' appears to be a key requirement for this role. {integration_approach}",
                before_example=None,  # Will be populated if specific context found
                after_example=self._generate_keyword_example(keyword, target_section),
                section_affected=target_section,
                impact_score=impact_score
            )
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def _generate_bullet_enhancement_suggestions(self, bullet_issues: List[BulletIssue], 
                                               resume: ParsedResume) -> List[Suggestion]:
        """Generate suggestions for improving bullet point quality."""
        suggestions = []
        
        # Group issues by type for better suggestions
        weak_verb_issues = [issue for issue in bullet_issues if issue.issue_type == "weak_verb"]
        vague_impact_issues = [issue for issue in bullet_issues if issue.issue_type == "vague_impact"]
        
        # Handle weak verb issues
        for issue in weak_verb_issues[:3]:  # Limit to top 3
            first_word = issue.bullet_text.split()[0].lower()
            better_verbs = self.verb_improvements.get(first_word, ['developed', 'implemented', 'created'])
            
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.BULLET_ENHANCEMENT,
                priority=2,
                title=f"Strengthen action verb in bullet point",
                description=f"Replace weak action verb '{first_word}' with a more impactful alternative.",
                reasoning=f"Strong action verbs make accomplishments more compelling and demonstrate proactive contribution.",
                before_example=issue.bullet_text,
                after_example=self._create_enhanced_bullet_example(issue.bullet_text, better_verbs[0]),
                section_affected=self._identify_bullet_section(issue.bullet_text, resume.sections),
                impact_score=0.6
            )
            
            suggestions.append(suggestion)
        
        # Handle vague impact issues
        for issue in vague_impact_issues[:2]:  # Limit to top 2
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.BULLET_ENHANCEMENT,
                priority=2,
                title="Make impact more specific",
                description="Replace vague terms with specific details about your accomplishments.",
                reasoning="Specific details help employers understand the scope and impact of your work.",
                before_example=issue.bullet_text,
                after_example=self._create_specific_impact_example(issue.bullet_text),
                section_affected=self._identify_bullet_section(issue.bullet_text, resume.sections),
                impact_score=0.5
            )
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def _generate_quantification_suggestions(self, bullets: List[str], 
                                          bullet_issues: List[BulletIssue]) -> List[Suggestion]:
        """Generate suggestions for adding quantification to bullets."""
        suggestions = []
        
        # Find bullets that lack quantification
        no_quant_issues = [issue for issue in bullet_issues if issue.issue_type == "no_quantification"]
        
        for issue in no_quant_issues[:3]:  # Limit to top 3
            # Determine what type of quantification would be most appropriate
            quant_type = self._suggest_quantification_type(issue.bullet_text)
            template = self.quantification_templates.get(quant_type, "Add specific numbers or metrics")
            
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.QUANTIFICATION,
                priority=1,  # High priority - quantification is very impactful
                title="Add quantification to demonstrate impact",
                description=f"Include specific numbers, percentages, or metrics to strengthen this accomplishment.",
                reasoning=f"Quantified achievements are more credible and memorable. {template}",
                before_example=issue.bullet_text,
                after_example=self._create_quantified_example(issue.bullet_text, quant_type),
                section_affected="experience",  # Most quantification happens in experience
                impact_score=0.8
            )
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def _generate_seniority_suggestions(self, seniority_mismatch, resume: ParsedResume, 
                                      job: JobAnalysis) -> List[Suggestion]:
        """Generate suggestions for aligning resume tone with job seniority level."""
        suggestions = []
        
        job_level = seniority_mismatch.job_level
        resume_tone = seniority_mismatch.resume_tone
        
        # Generate appropriate suggestion based on mismatch type
        if job_level in ['senior', 'lead'] and resume_tone in ['junior', 'mid']:
            # Need to elevate language
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.SENIORITY_ALIGNMENT,
                priority=2,
                title="Elevate language to match senior-level expectations",
                description=f"Your resume tone appears {resume_tone}-level, but this is a {job_level} position.",
                reasoning="Senior roles expect language that demonstrates leadership, strategic thinking, and ownership of outcomes.",
                before_example="Worked on team projects and helped with development tasks",
                after_example="Led cross-functional development initiatives and architected scalable solutions",
                section_affected="experience",
                impact_score=0.7
            )
            suggestions.append(suggestion)
            
        elif job_level in ['junior', 'mid'] and resume_tone in ['senior', 'lead']:
            # Need to moderate language
            suggestion = Suggestion(
                id=str(uuid.uuid4()),
                type=SuggestionType.SENIORITY_ALIGNMENT,
                priority=3,  # Lower priority - being overqualified is less problematic
                title="Consider moderating senior-level language",
                description=f"Your resume shows {resume_tone}-level language for a {job_level} position.",
                reasoning="While strong experience is positive, ensure your language matches the role's expectations to avoid appearing overqualified.",
                before_example="Architected enterprise-wide solutions and directed strategic initiatives",
                after_example="Contributed to system design and participated in strategic planning",
                section_affected="experience",
                impact_score=0.4
            )
            suggestions.append(suggestion)
        
        return suggestions
    
    def prioritize_suggestions(self, suggestions: List[Suggestion]) -> List[Suggestion]:
        """
        Prioritize suggestions based on potential impact and importance.
        
        Args:
            suggestions: List of suggestions to prioritize
            
        Returns:
            Sorted list with highest impact suggestions first
        """
        # Apply safety checks to all suggestions before prioritizing
        safe_suggestions = []
        for suggestion in suggestions:
            if self._is_suggestion_safe(suggestion):
                safe_suggestions.append(suggestion)
            else:
                logger.warning(f"Filtered unsafe suggestion: {suggestion.title}")
        
        # Sort by priority (1=high, 2=medium, 3=low) then by impact score (high to low)
        return sorted(safe_suggestions, key=lambda s: (s.priority, -s.impact_score))
    
    def _is_suggestion_safe(self, suggestion: Suggestion) -> bool:
        """
        Verify that a suggestion doesn't modify protected information.
        
        Args:
            suggestion: Suggestion to validate
            
        Returns:
            True if suggestion is safe, False otherwise
        """
        # Check if suggestion attempts to modify protected information
        if suggestion.before_example:
            if self._contains_protected_info(suggestion.before_example):
                # If the before example contains protected info, ensure the after example
                # doesn't modify that protected information
                if suggestion.after_example:
                    return self._preserves_protected_info(
                        suggestion.before_example, 
                        suggestion.after_example
                    )
        
        # Check if suggestion description mentions modifying protected zones
        unsafe_modification_keywords = [
            'change company name', 'modify employer', 'update dates', 'alter timeline',
            'change university', 'modify degree', 'update graduation', 'change title'
        ]
        
        description_lower = suggestion.description.lower()
        reasoning_lower = suggestion.reasoning.lower()
        
        for unsafe_keyword in unsafe_modification_keywords:
            if unsafe_keyword in description_lower or unsafe_keyword in reasoning_lower:
                return False
        
        return True
    
    def _contains_protected_info(self, text: str) -> bool:
        """Check if text contains hard-protected information patterns."""
        for category, patterns in self.hard_protected_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return True
        return False
    
    def _preserves_protected_info(self, before_text: str, after_text: str) -> bool:
        """
        Verify that hard-protected information is preserved between before and after examples.
        Allows changes to soft-protected info like job titles.
        
        Args:
            before_text: Original text
            after_text: Modified text
            
        Returns:
            True if hard-protected info is preserved, False otherwise
        """
        # Extract hard-protected information from both texts
        before_protected = self._extract_protected_info(before_text)
        after_protected = self._extract_protected_info(after_text)
        
        # Check if all hard-protected info categories are preserved
        HARD_PROTECTED_CATEGORIES = ['dates', 'companies', 'institutions', 'degrees']
        
        for category in HARD_PROTECTED_CATEGORIES:
            before_items = before_protected.get(category, set())
            after_items = after_protected.get(category, set())
            
            # All items from before must still be present in after
            if not before_items.issubset(after_items):
                return False
        
        return True
    
    def _extract_protected_info(self, text: str) -> Dict[str, Set[str]]:
        """Extract all hard-protected information from text, categorized by type."""
        protected_info = {}
        
        for category, patterns in self.hard_protected_patterns.items():
            protected_items = set()
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                protected_items.update(matches)
            
            # Normalize company names (strip leading 'at ', '@', etc.)
            if category == 'companies':
                cleaned = set()
                for item in protected_items:
                    cleaned.add(re.sub(r'^\bat\s+', '', item, flags=re.IGNORECASE))
                protected_items = cleaned
            
            protected_info[category] = protected_items
        
        return protected_info
    
    def _ensure_natural_skill_integration(self, keyword: str, context: str) -> str:
        """
        Ensure skill integration suggestions are natural and contextual.
        
        Args:
            keyword: Skill/keyword to integrate
            context: Context where skill should be integrated
            
        Returns:
            Natural integration suggestion
        """
        keyword_lower = keyword.lower()
        
        # Technical skills integration patterns
        if keyword_lower in ['python', 'java', 'javascript', 'typescript']:
            return self._get_programming_language_integration(keyword, context)
        elif keyword_lower in ['react', 'angular', 'vue', 'node.js']:
            return self._get_framework_integration(keyword, context)
        elif keyword_lower in ['aws', 'azure', 'gcp']:
            return self._get_cloud_platform_integration(keyword, context)
        elif keyword_lower in ['docker', 'kubernetes']:
            return self._get_containerization_integration(keyword, context)
        elif keyword_lower in ['agile', 'scrum']:
            return self._get_methodology_integration(keyword, context)
        else:
            return self._get_general_skill_integration(keyword, context)
    
    def _get_programming_language_integration(self, language: str, context: str) -> str:
        """Generate natural integration for programming languages."""
        templates = [
            f"Developed {context} application using {language}",
            f"Implemented {context} solution in {language}",
            f"Built {context} system leveraging {language}",
            f"Created {context} tools using {language}"
        ]
        
        # Choose template based on context
        if 'web' in context.lower():
            return f"Built web application using {language} for {context}"
        elif 'data' in context.lower():
            return f"Developed data processing pipeline using {language}"
        elif 'automation' in context.lower():
            return f"Created automation scripts using {language}"
        else:
            return templates[0]
    
    def _get_framework_integration(self, framework: str, context: str) -> str:
        """Generate natural integration for frameworks."""
        if framework.lower() == 'react':
            return f"Built responsive user interface using React for {context}"
        elif framework.lower() == 'angular':
            return f"Developed single-page application using Angular for {context}"
        elif framework.lower() == 'vue':
            return f"Created interactive web application using Vue.js for {context}"
        elif framework.lower() == 'node.js':
            return f"Built backend API using Node.js to support {context}"
        else:
            return f"Implemented {context} using {framework} framework"
    
    def _get_cloud_platform_integration(self, platform: str, context: str) -> str:
        """Generate natural integration for cloud platforms."""
        templates = {
            'aws': f"Deployed {context} on AWS infrastructure using EC2, S3, and RDS",
            'azure': f"Implemented {context} solution on Microsoft Azure platform",
            'gcp': f"Built {context} using Google Cloud Platform services"
        }
        return templates.get(platform.lower(), f"Deployed {context} on {platform}")
    
    def _get_containerization_integration(self, tool: str, context: str) -> str:
        """Generate natural integration for containerization tools."""
        if tool.lower() == 'docker':
            return f"Containerized {context} application using Docker for consistent deployment"
        elif tool.lower() == 'kubernetes':
            return f"Orchestrated {context} services using Kubernetes for scalability"
        else:
            return f"Implemented {context} using {tool} for container management"
    
    def _get_methodology_integration(self, methodology: str, context: str) -> str:
        """Generate natural integration for development methodologies."""
        if methodology.lower() == 'agile':
            return f"Collaborated in Agile environment for {context}, participating in sprints and retrospectives"
        elif methodology.lower() == 'scrum':
            return f"Followed Scrum methodology for {context}, engaging in daily standups and sprint planning"
        else:
            return f"Applied {methodology} practices in {context} development"
    
    def validate_suggestion_safety(self, suggestions: List[Suggestion], 
                                 protected_zones: List[str]) -> List[Suggestion]:
        """
        Validate that suggestions don't recommend modifying protected information.
        
        Args:
            suggestions: List of suggestions to validate
            protected_zones: List of protected information categories
            
        Returns:
            Filtered list of safe suggestions
        """
        safe_suggestions = []
        
        for suggestion in suggestions:
            # Check if suggestion violates any protected zones
            is_safe = True
            
            # Check suggestion content for protected zone violations
            suggestion_text = f"{suggestion.description} {suggestion.reasoning}".lower()
            
            for protected_zone in protected_zones:
                zone_lower = protected_zone.lower()
                
                # Check for direct mentions of modifying protected information
                violation_patterns = [
                    f"change {zone_lower}",
                    f"modify {zone_lower}",
                    f"update {zone_lower}",
                    f"alter {zone_lower}",
                    f"replace {zone_lower}"
                ]
                
                for pattern in violation_patterns:
                    if pattern in suggestion_text:
                        is_safe = False
                        logger.warning(f"Suggestion violates protected zone '{protected_zone}': {suggestion.title}")
                        break
                
                if not is_safe:
                    break
            
            # Additional safety check for examples
            if is_safe and suggestion.before_example and suggestion.after_example:
                if not self._preserves_protected_info(suggestion.before_example, suggestion.after_example):
                    is_safe = False
                    logger.warning(f"Suggestion modifies protected information: {suggestion.title}")
            
            if is_safe:
                safe_suggestions.append(suggestion)
        
        return safe_suggestions
    
    def _get_general_skill_integration(self, skill: str, context: str) -> str:
        """Generate natural integration for general skills."""
        return f"Utilized {skill} expertise to enhance {context} and improve outcomes"
    
    def _determine_target_section(self, keyword: str, sections: Dict[str, str]) -> str:
        """Determine the best section to add a missing keyword."""
        keyword_lower = keyword.lower()
        
        # Technical skills usually go in skills section
        technical_indicators = ['python', 'java', 'javascript', 'react', 'sql', 'aws', 'docker']
        if any(tech in keyword_lower for tech in technical_indicators):
            return "skills" if "skills" in sections else "experience"
        
        # Soft skills and methodologies often fit in experience
        soft_indicators = ['agile', 'scrum', 'leadership', 'communication', 'collaboration']
        if any(soft in keyword_lower for soft in soft_indicators):
            return "experience"
        
        # Default to experience section
        return "experience"
    
    def _suggest_keyword_integration(self, keyword: str, target_section: str) -> str:
        """Suggest how to naturally integrate a keyword."""
        # Use natural integration for better suggestions
        if target_section == "skills":
            return f"Consider adding '{keyword}' to your technical skills section."
        
        # For experience section, use natural integration methods
        context = "project development"  # Default context
        natural_integration = self._ensure_natural_skill_integration(keyword, context)
        
        return f"Integrate '{keyword}' naturally: '{natural_integration}'"
    
    def _calculate_keyword_impact(self, keyword: str, technical_skills: List[str], 
                                soft_skills: List[str]) -> float:
        """Calculate the impact score for a missing keyword."""
        keyword_lower = keyword.lower()
        
        # High impact for core technical skills
        if keyword_lower in [skill.lower() for skill in technical_skills]:
            return 0.9
        
        # Medium-high impact for important soft skills
        if keyword_lower in [skill.lower() for skill in soft_skills]:
            return 0.7
        
        # Medium impact for general keywords
        return 0.6
    
    def _generate_keyword_example(self, keyword: str, section: str) -> str:
        """Generate an example of how to incorporate a keyword."""
        if section == "skills":
            return f"Technical Skills: Python, JavaScript, {keyword}, SQL, Git"
        
        # Use natural integration for experience section examples
        context = "system development"
        return self._ensure_natural_skill_integration(keyword, context)
    
    def _create_enhanced_bullet_example(self, original_bullet: str, better_verb: str) -> str:
        """Create an enhanced version of a bullet with a stronger action verb."""
        words = original_bullet.split()
        if words:
            words[0] = better_verb.capitalize()
            return ' '.join(words)
        return original_bullet
    
    def _create_specific_impact_example(self, original_bullet: str) -> str:
        """Create a more specific version of a vague bullet."""
        # Replace common vague terms with specific alternatives
        replacements = {
            'various': 'multiple client',
            'multiple': '15+',
            'several': '5-7',
            'many': 'numerous',
            'some': 'key',
            'different': 'diverse',
            'numerous': '20+'
        }
        
        enhanced = original_bullet
        for vague, specific in replacements.items():
            enhanced = re.sub(rf'\b{vague}\b', specific, enhanced, flags=re.IGNORECASE)
        
        return enhanced
    
    def _identify_bullet_section(self, bullet_text: str, sections: Dict[str, str]) -> str:
        """Identify which section a bullet point belongs to."""
        # Check if bullet appears in any section
        for section_name, section_content in sections.items():
            if bullet_text in section_content:
                return section_name
        
        # Default to experience if not found
        return "experience"
    
    def _suggest_quantification_type(self, bullet_text: str) -> str:
        """Suggest the most appropriate type of quantification for a bullet."""
        bullet_lower = bullet_text.lower()
        
        if any(word in bullet_lower for word in ['team', 'group', 'people', 'developers']):
            return 'team_size'
        elif any(word in bullet_lower for word in ['project', 'delivery', 'completed']):
            return 'time_period'
        elif any(word in bullet_lower for word in ['improved', 'increased', 'reduced', 'optimized']):
            return 'percentage'
        elif any(word in bullet_lower for word in ['cost', 'budget', 'revenue', 'savings']):
            return 'dollar_amount'
        elif any(word in bullet_lower for word in ['users', 'customers', 'clients']):
            return 'user_count'
        elif any(word in bullet_lower for word in ['performance', 'speed', 'efficiency']):
            return 'performance'
        else:
            return 'project_count'
    
    def _create_quantified_example(self, original_bullet: str, quant_type: str) -> str:
        """Create a quantified version of a bullet point."""
        examples = {
            'team_size': original_bullet + " (team of 5 developers)",
            'time_period': original_bullet + " within 3-month timeline",
            'percentage': original_bullet + ", improving efficiency by 25%",
            'dollar_amount': original_bullet + ", saving $50K annually",
            'user_count': original_bullet + " for 10,000+ active users",
            'project_count': original_bullet + " across 12+ projects",
            'performance': original_bullet + ", achieving 99.9% uptime"
        }
        
        return examples.get(quant_type, original_bullet + " [add specific metrics]")