"""
Alignment Engine Module

Compares resume content against job requirements to identify gaps,
assess bullet quality, and detect seniority mismatches.
"""

import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional, Set
from enum import Enum
import logging

from .job_analysis import JobAnalysis, SeniorityLevel
from .resume_parser import ParsedResume

logger = logging.getLogger(__name__)


class SuggestionType(Enum):
    """Types of suggestions that can be generated."""
    MISSING_KEYWORD = "missing_keyword"
    BULLET_ENHANCEMENT = "bullet_enhancement"
    SENIORITY_ALIGNMENT = "seniority_alignment"
    QUANTIFICATION = "quantification"


@dataclass
class BulletIssue:
    """Represents an issue with a resume bullet point."""
    bullet_text: str
    issue_type: str  # "weak_verb", "no_quantification", "vague_impact"
    suggestion: str
    priority: int  # 1=high, 2=medium, 3=low


@dataclass
class SeniorityMismatch:
    """Represents a mismatch between resume tone and job seniority level."""
    job_level: str
    resume_tone: str
    confidence: float
    indicators: List[str]
    suggestion: str


@dataclass
class GapAnalysis:
    """Analysis of keyword gaps between resume and job description."""
    missing_keywords: List[str]
    present_keywords: List[str]
    gap_percentage: float
    critical_missing: List[str]  # High-priority missing keywords


@dataclass
class AlignmentResult:
    """Complete alignment analysis between resume and job description."""
    heuristic_score: float  # 0.0-1.0, with disclaimers
    score_disclaimer: str  # Important disclaimer about score limitations
    keyword_gaps: List[str]
    bullet_quality_issues: List[BulletIssue]
    seniority_mismatch: Optional[SeniorityMismatch]
    protected_zones: List[str]
    qualitative_insights: List[str]
    gap_analysis: GapAnalysis


class AlignmentEngine:
    """Analyzes alignment between resumes and job descriptions."""
    
    def __init__(self):
        """Initialize the alignment engine with analysis patterns."""
        # Strong action verbs for bullet points
        self.strong_action_verbs = {
            'achieved', 'built', 'created', 'designed', 'developed', 'engineered',
            'implemented', 'improved', 'increased', 'led', 'managed', 'optimized',
            'reduced', 'resolved', 'streamlined', 'transformed', 'delivered',
            'established', 'launched', 'modernized', 'automated', 'architected',
            'collaborated', 'coordinated', 'facilitated', 'mentored', 'trained'
        }
        
        # Weak action verbs that should be improved
        self.weak_action_verbs = {
            'worked', 'helped', 'assisted', 'participated', 'involved', 'responsible',
            'duties', 'tasks', 'handled', 'dealt', 'used', 'familiar', 'exposed',
            'learned', 'studied', 'observed', 'attended', 'supported'
        }
        
        # Quantification indicators
        self.quantification_patterns = [
            r'\d+%',  # Percentages
            r'\$\d+',  # Dollar amounts
            r'\d+\s*(?:million|thousand|k|m)\b',  # Large numbers
            r'\d+\s*(?:users|customers|clients|projects|teams|people)',  # Counts
            r'\d+\s*(?:hours|days|weeks|months|years)',  # Time periods
            r'\d+x\s*(?:faster|improvement|increase)',  # Multipliers
        ]
        
        # Seniority tone indicators
        self.seniority_tone_patterns = {
            'junior': {
                'indicators': ['learned', 'assisted', 'supported', 'helped', 'participated', 'contributed'],
                'negative_indicators': ['led', 'managed', 'architected', 'designed', 'mentored']
            },
            'mid': {
                'indicators': ['developed', 'implemented', 'built', 'created', 'improved', 'collaborated'],
                'negative_indicators': ['assisted', 'helped', 'learned']
            },
            'senior': {
                'indicators': ['led', 'managed', 'architected', 'designed', 'mentored', 'established', 'transformed'],
                'negative_indicators': ['assisted', 'helped', 'learned', 'participated']
            },
            'lead': {
                'indicators': ['led', 'managed', 'directed', 'established', 'transformed', 'mentored', 'architected'],
                'negative_indicators': ['assisted', 'helped', 'learned', 'participated', 'supported']
            }
        }
        
        # Protected information patterns (should never be modified)
        self.protected_patterns = [
            r'\b\d{4}\s*[-–]\s*\d{4}\b',  # Date ranges
            r'\b\d{4}\s*[-–]\s*(?:present|current)\b',  # Date to present
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b',  # Month Year
            r'\b[A-Z][a-z]+\s+(?:University|College|Institute|School)\b',  # Institution names
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|LLC|Corp|Company|Technologies|Systems)\b',  # Company names
        ]
    
    def calculate_alignment(self, resume: ParsedResume, job: JobAnalysis) -> AlignmentResult:
        """
        Calculate comprehensive alignment between resume and job description.
        
        Args:
            resume: Parsed resume data
            job: Job analysis data
            
        Returns:
            AlignmentResult with comprehensive analysis
        """
        try:
            # Analyze keyword gaps
            gap_analysis = self.analyze_keyword_gaps(resume.keywords, job.extracted_keywords)
            
            # Assess bullet quality
            bullet_issues = self.assess_bullet_quality(resume.bullets)
            
            # Detect seniority mismatch
            seniority_mismatch = self.detect_seniority_mismatch(resume, job.seniority_level)
            
            # Identify protected zones
            protected_zones = self.identify_protected_zones(resume.original_latex)
            
            # Generate qualitative insights
            qualitative_insights = self.generate_qualitative_insights(
                gap_analysis, bullet_issues, seniority_mismatch
            )
            
            # Calculate heuristic score
            heuristic_score = self.calculate_heuristic_score(
                gap_analysis, bullet_issues, seniority_mismatch
            )
            
            # Generate score disclaimer
            score_disclaimer = self.generate_score_disclaimer(heuristic_score)
            
            return AlignmentResult(
                heuristic_score=heuristic_score,
                score_disclaimer=score_disclaimer,
                keyword_gaps=gap_analysis.missing_keywords,
                bullet_quality_issues=bullet_issues,
                seniority_mismatch=seniority_mismatch,
                protected_zones=protected_zones,
                qualitative_insights=qualitative_insights,
                gap_analysis=gap_analysis
            )
            
        except Exception as e:
            logger.error(f"Error calculating alignment: {str(e)}")
            raise ValueError(f"Failed to calculate alignment: {str(e)}")
    
    def analyze_keyword_gaps(self, resume_keywords: List[str], job_keywords: List[str]) -> GapAnalysis:
        """
        Analyze gaps between resume keywords and job requirements.
        
        Args:
            resume_keywords: Keywords extracted from resume
            job_keywords: Keywords extracted from job description
            
        Returns:
            GapAnalysis with detailed keyword comparison
        """
        logger.info(f"🔍 DEBUG: Resume keywords extracted: {resume_keywords}")
        logger.info(f"🔍 DEBUG: Job keywords extracted: {job_keywords}")
        
        # Normalize keywords to handle variations and case sensitivity
        resume_set = self._normalize_keywords(resume_keywords)
        job_set = self._normalize_keywords(job_keywords)
        
        logger.info(f"🔍 DEBUG: Normalized resume keywords: {list(resume_set)}")
        logger.info(f"🔍 DEBUG: Normalized job keywords: {list(job_set)}")
        
        # Add intelligent keyword matching - recognize related technologies
        enhanced_resume_set = resume_set.copy()
        
        # Add implied keywords based on technologies found in resume
        keyword_implications = {
            'pyspark': ['python', 'spark'],
            'pytorch': ['python'],
            'tensorflow': ['python'],
            'django': ['python'],
            'flask': ['python'],
            'pandas': ['python'],
            'numpy': ['python'],
            'javascript': ['js'],
            'typescript': ['javascript', 'js'],
            'nodejs': ['javascript', 'node'],
            'reactjs': ['react', 'javascript'],
            'vuejs': ['vue', 'javascript'],
        }
        
        for resume_keyword in resume_set:
            if resume_keyword in keyword_implications:
                enhanced_resume_set.update(keyword_implications[resume_keyword])
                logger.info(f"🔍 DEBUG: Added implied keywords for '{resume_keyword}': {keyword_implications[resume_keyword]}")
        
        # Add keyword variations and synonyms
        enhanced_resume_set = self._add_keyword_variations(enhanced_resume_set)
        
        logger.info(f"🔍 DEBUG: Enhanced resume keywords: {list(enhanced_resume_set)}")
        
        # Find missing and present keywords using enhanced set
        missing_keywords = list(job_set - enhanced_resume_set)
        present_keywords = list(job_set & enhanced_resume_set)
        
        logger.info(f"🔍 DEBUG: Missing keywords: {missing_keywords}")
        logger.info(f"🔍 DEBUG: Present keywords: {present_keywords}")
        
        # Calculate gap percentage
        total_job_keywords = len(job_set)
        gap_percentage = len(missing_keywords) / total_job_keywords if total_job_keywords > 0 else 0.0
        
        # Identify critical missing keywords (technical skills are higher priority)
        critical_missing = []
        technical_indicators = ['python', 'java', 'javascript', 'react', 'sql', 'aws', 'docker', 'kubernetes']
        
        for keyword in missing_keywords:
            if any(tech in keyword.lower() for tech in technical_indicators):
                critical_missing.append(keyword)
        
        # If no technical keywords missing, take top missing keywords
        if not critical_missing:
            critical_missing = missing_keywords[:5]  # Top 5 missing
        
        return GapAnalysis(
            missing_keywords=missing_keywords,
            present_keywords=present_keywords,
            gap_percentage=gap_percentage,
            critical_missing=critical_missing
        )
    
    def _normalize_keywords(self, keywords: List[str]) -> set:
        """
        Normalize keywords to handle case sensitivity and common variations.
        
        Args:
            keywords: List of keywords to normalize
            
        Returns:
            Set of normalized keywords
        """
        normalized = set()
        
        for keyword in keywords:
            # Convert to lowercase
            kw_lower = keyword.lower().strip()
            
            # Skip very short or empty keywords
            if len(kw_lower) < 2:
                continue
            
            # Handle common variations and synonyms
            keyword_mappings = {
                # Cloud platforms
                'amazon web services': 'aws',
                'amazon aws': 'aws',
                'microsoft azure': 'azure',
                'google cloud platform': 'gcp',
                'google cloud': 'gcp',
                
                # Programming languages
                'javascript': 'javascript',
                'js': 'javascript',
                'typescript': 'typescript',
                'ts': 'typescript',
                'python3': 'python',
                'python2': 'python',
                'java script': 'javascript',
                
                # Databases
                'postgresql': 'postgresql',
                'postgres': 'postgresql',
                'mysql': 'mysql',
                'sql server': 'sql',
                'microsoft sql server': 'sql',
                
                # Frameworks
                'reactjs': 'react',
                'react.js': 'react',
                'vuejs': 'vue',
                'vue.js': 'vue',
                'nodejs': 'node',
                'node.js': 'node',
                'angularjs': 'angular',
                'angular.js': 'angular',
                
                # DevOps tools
                'kubernetes': 'kubernetes',
                'k8s': 'kubernetes',
                'docker': 'docker',
                'containerization': 'docker',
                
                # Methodologies
                'agile methodology': 'agile',
                'scrum methodology': 'scrum',
                'agile development': 'agile',
                'scrum development': 'scrum',
            }
            
            # Apply mappings
            normalized_kw = keyword_mappings.get(kw_lower, kw_lower)
            normalized.add(normalized_kw)
            
            # Also add the original (for exact matches)
            normalized.add(kw_lower)
        
        return normalized
    
    def _add_keyword_variations(self, keywords: set) -> set:
        """
        Add common variations and abbreviations for existing keywords.
        
        Args:
            keywords: Set of existing keywords
            
        Returns:
            Enhanced set with variations
        """
        enhanced = keywords.copy()
        
        # Add variations for keywords we already have
        variations = {
            'aws': ['amazon web services', 'amazon aws'],
            'gcp': ['google cloud platform', 'google cloud'],
            'azure': ['microsoft azure'],
            'javascript': ['js', 'java script'],
            'typescript': ['ts'],
            'postgresql': ['postgres'],
            'kubernetes': ['k8s'],
            'react': ['reactjs', 'react.js'],
            'vue': ['vuejs', 'vue.js'],
            'node': ['nodejs', 'node.js'],
            'angular': ['angularjs', 'angular.js'],
        }
        
        for keyword in keywords:
            if keyword in variations:
                enhanced.update(variations[keyword])
        
        return enhanced
    
    def assess_bullet_quality(self, bullets: List[str]) -> List[BulletIssue]:
        """
        Assess the quality of resume bullet points.
        
        Args:
            bullets: List of bullet point text
            
        Returns:
            List of BulletIssue objects identifying problems
        """
        issues = []
        
        for bullet in bullets:
            bullet_lower = bullet.lower()
            
            # Check for weak action verbs
            first_word = bullet_lower.split()[0] if bullet_lower.split() else ""
            if first_word in self.weak_action_verbs:
                issues.append(BulletIssue(
                    bullet_text=bullet,
                    issue_type="weak_verb",
                    suggestion=f"Replace '{first_word}' with a stronger action verb like 'developed', 'implemented', or 'created'",
                    priority=2
                ))
            
            # Check for lack of quantification
            has_quantification = any(
                re.search(pattern, bullet, re.IGNORECASE) 
                for pattern in self.quantification_patterns
            )
            
            if not has_quantification and len(bullet) > 20:  # Only check substantial bullets
                issues.append(BulletIssue(
                    bullet_text=bullet,
                    issue_type="no_quantification",
                    suggestion="Add specific numbers, percentages, or metrics to demonstrate impact",
                    priority=1  # High priority
                ))
            
            # Check for vague impact statements
            vague_terms = ['various', 'multiple', 'several', 'many', 'some', 'different', 'numerous']
            if any(term in bullet_lower for term in vague_terms):
                issues.append(BulletIssue(
                    bullet_text=bullet,
                    issue_type="vague_impact",
                    suggestion="Replace vague terms with specific details about what you accomplished",
                    priority=2
                ))
        
        return issues
    
    def detect_seniority_mismatch(self, resume: ParsedResume, job_seniority: SeniorityLevel) -> Optional[SeniorityMismatch]:
        """
        Detect mismatches between resume tone and job seniority level.
        
        Args:
            resume: Parsed resume data
            job_seniority: Expected seniority level from job
            
        Returns:
            SeniorityMismatch if detected, None otherwise
        """
        # Analyze resume tone based on action verbs used
        resume_text = resume.extracted_text.lower()
        
        # Count indicators for each seniority level
        tone_scores = {'junior': 0, 'mid': 0, 'senior': 0, 'lead': 0}
        
        for level, patterns in self.seniority_tone_patterns.items():
            # Positive indicators
            for indicator in patterns['indicators']:
                tone_scores[level] += resume_text.count(indicator)
            
            # Negative indicators (subtract from score)
            for neg_indicator in patterns['negative_indicators']:
                tone_scores[level] -= resume_text.count(neg_indicator) * 0.5
        
        # Determine dominant resume tone
        if not any(score > 0 for score in tone_scores.values()):
            return None  # No clear tone detected
        
        resume_tone = max(tone_scores.keys(), key=lambda k: tone_scores[k])
        confidence = tone_scores[resume_tone] / sum(max(0, score) for score in tone_scores.values())
        
        # Check for mismatch
        job_level = job_seniority.level
        
        # Define mismatch conditions
        mismatches = {
            ('junior', 'senior'): "Resume shows senior-level language for a junior position",
            ('junior', 'lead'): "Resume shows leadership language for a junior position", 
            ('senior', 'junior'): "Resume shows junior-level language for a senior position",
            ('lead', 'junior'): "Resume shows junior-level language for a lead position",
            ('lead', 'mid'): "Resume shows mid-level language for a lead position"
        }
        
        mismatch_key = (job_level, resume_tone)
        if mismatch_key in mismatches and confidence > 0.3:
            return SeniorityMismatch(
                job_level=job_level,
                resume_tone=resume_tone,
                confidence=confidence,
                indicators=[f"Resume tone: {resume_tone}", f"Job level: {job_level}"],
                suggestion=mismatches[mismatch_key]
            )
        
        return None
    
    def identify_protected_zones(self, latex_content: str) -> List[str]:
        """
        Identify protected information that should never be modified.
        
        Args:
            latex_content: Original LaTeX resume content
            
        Returns:
            List of protected information categories found
        """
        protected_categories = set()
        
        # Check for date patterns
        date_patterns = [
            r'\b\d{4}\s*[-–]\s*\d{4}\b',  # Date ranges like 2020-2023
            r'\b\d{4}\s*[-–]\s*(?:present|current)\b',  # Date to present
            r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4}\b',  # Month Year
            r'\b\d{1,2}/\d{4}\b',  # MM/YYYY format
        ]
        
        for pattern in date_patterns:
            if re.search(pattern, latex_content, re.IGNORECASE):
                protected_categories.add("Employment dates and durations")
                break
        
        # Check for educational institutions
        education_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:University|College|Institute|School)\b',
            r'\b(?:University|College|Institute|School)\s+of\s+[A-Z][a-z]+\b',
            r'\b[A-Z]{2,}\s*(?:University|College)\b',  # Acronym universities
        ]
        
        for pattern in education_patterns:
            if re.search(pattern, latex_content, re.IGNORECASE):
                protected_categories.add("Educational institution names")
                break
        
        # Check for company names
        company_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|LLC|Corp|Company|Technologies|Systems|Solutions)\b',
            r'\b(?:Google|Microsoft|Apple|Amazon|Facebook|Meta|Netflix|Tesla|IBM|Oracle)\b',
            r'\b[A-Z]{2,}\s+(?:Inc|LLC|Corp)\b',  # Acronym companies
        ]
        
        for pattern in company_patterns:
            if re.search(pattern, latex_content, re.IGNORECASE):
                protected_categories.add("Company and employer names")
                break
        
        # Check for job titles (common patterns)
        title_patterns = [
            r'\b(?:Senior|Junior|Lead|Principal|Staff)\s+(?:Software|Data|Systems)\s+(?:Engineer|Developer|Analyst)\b',
            r'\b(?:Software|Data|Systems|Web|Mobile)\s+(?:Engineer|Developer|Analyst|Architect)\b',
            r'\b(?:Product|Project|Engineering|Technical)\s+Manager\b',
            r'\b(?:Director|VP|Chief)\s+of\s+(?:Engineering|Technology|Product)\b',
        ]
        
        for pattern in title_patterns:
            if re.search(pattern, latex_content, re.IGNORECASE):
                protected_categories.add("Job titles and positions")
                break
        
        # Check for degree information
        degree_patterns = [
            r'\b(?:Bachelor|Master|PhD|BS|MS|BA|MA|MBA)\s+(?:of\s+)?(?:Science|Arts|Engineering|Business)\b',
            r'\b(?:Bachelor|Master)\'?s\s+(?:degree\s+)?in\s+[A-Z][a-z]+\b',
        ]
        
        for pattern in degree_patterns:
            if re.search(pattern, latex_content, re.IGNORECASE):
                protected_categories.add("Degree types and fields of study")
                break
        
        # Always include these as protected (even if not detected)
        essential_protected = [
            "Personal contact information",
            "Employment history accuracy",
            "Educational credentials"
        ]
        
        protected_categories.update(essential_protected)
        
        return sorted(list(protected_categories))
    
    def generate_qualitative_insights(self, gap_analysis: GapAnalysis, 
                                    bullet_issues: List[BulletIssue],
                                    seniority_mismatch: Optional[SeniorityMismatch]) -> List[str]:
        """
        Generate qualitative insights about the alignment.
        
        Args:
            gap_analysis: Keyword gap analysis
            bullet_issues: Bullet quality issues
            seniority_mismatch: Seniority mismatch if detected
            
        Returns:
            List of qualitative insight strings
        """
        insights = []
        
        # Keyword gap insights
        if gap_analysis.gap_percentage > 0.5:
            insights.append(f"Resume is missing {len(gap_analysis.missing_keywords)} key terms from the job description")
        elif gap_analysis.gap_percentage > 0.3:
            insights.append("Resume covers most job requirements but could include more specific keywords")
        else:
            insights.append("Resume has strong keyword alignment with job requirements")
        
        # Bullet quality insights
        weak_verb_count = len([issue for issue in bullet_issues if issue.issue_type == "weak_verb"])
        no_quant_count = len([issue for issue in bullet_issues if issue.issue_type == "no_quantification"])
        
        if weak_verb_count > 2:
            insights.append("Multiple bullet points use weak action verbs that could be strengthened")
        
        if no_quant_count > 3:
            insights.append("Many accomplishments lack quantification - adding metrics would strengthen impact")
        
        # Seniority insights
        if seniority_mismatch:
            insights.append(f"Resume tone may not match job level: {seniority_mismatch.suggestion}")
        
        # Overall assessment
        if len(bullet_issues) < 3 and gap_analysis.gap_percentage < 0.3:
            insights.append("Resume shows strong overall alignment with job requirements")
        elif len(bullet_issues) > 5 or gap_analysis.gap_percentage > 0.6:
            insights.append("Resume would benefit from significant improvements in content and keyword alignment")
        
        return insights
    
    def calculate_heuristic_score(self, gap_analysis: GapAnalysis,
                                bullet_issues: List[BulletIssue],
                                seniority_mismatch: Optional[SeniorityMismatch]) -> float:
        """
        Calculate a simple heuristic alignment score.
        
        Args:
            gap_analysis: Keyword gap analysis
            bullet_issues: Bullet quality issues
            seniority_mismatch: Seniority mismatch if detected
            
        Returns:
            Score between 0.0 and 1.0
        """
        # Start with keyword alignment (40% of score)
        keyword_score = max(0.0, 1.0 - gap_analysis.gap_percentage)
        
        # Bullet quality score (40% of score)
        high_priority_issues = len([issue for issue in bullet_issues if issue.priority == 1])
        medium_priority_issues = len([issue for issue in bullet_issues if issue.priority == 2])
        
        # Penalize based on issues (assuming max 10 bullets)
        bullet_penalty = (high_priority_issues * 0.1) + (medium_priority_issues * 0.05)
        bullet_score = max(0.0, 1.0 - bullet_penalty)
        
        # Seniority alignment score (20% of score)
        seniority_score = 0.7 if seniority_mismatch and seniority_mismatch.confidence > 0.5 else 1.0
        
        # Weighted average
        final_score = (keyword_score * 0.4) + (bullet_score * 0.4) + (seniority_score * 0.2)
        
        return round(final_score, 2)
    
    def generate_score_disclaimer(self, score: float) -> str:
        """
        Generate appropriate disclaimer for the heuristic score.
        
        Args:
            score: The calculated heuristic score
            
        Returns:
            Disclaimer text explaining score limitations
        """
        base_disclaimer = (
            "⚠️ IMPORTANT: This is a heuristic alignment score, NOT a real ATS score. "
            "It provides a rough estimate of resume-job alignment based on keyword matching "
            "and content analysis. Actual ATS systems use proprietary algorithms that "
            "cannot be replicated. Use this score as guidance only."
        )
        
        if score >= 0.8:
            return base_disclaimer + " Your resume shows strong alignment with the job requirements."
        elif score >= 0.6:
            return base_disclaimer + " Your resume has good alignment but could be improved."
        elif score >= 0.4:
            return base_disclaimer + " Your resume needs significant improvements to better match the job."
        else:
            return base_disclaimer + " Your resume requires major revisions to align with this job."