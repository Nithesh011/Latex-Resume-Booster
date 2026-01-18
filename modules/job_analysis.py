"""
Job Analysis Module

Extracts and categorizes key requirements from job descriptions using
simple pattern matching and keyword recognition.
"""

import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Set, Dict
import logging

logger = logging.getLogger(__name__)

@dataclass
class SeniorityLevel:
    """Represents detected seniority level from job description."""
    level: str  # "junior", "mid", "senior", "lead"
    confidence: float  # 0.0 to 1.0
    indicators: List[str]  # Words/phrases that indicated this level

@dataclass
class JobAnalysis:
    """Complete analysis of a job description."""
    id: str
    original_text: str
    extracted_keywords: List[str]
    technical_skills: List[str]
    soft_skills: List[str]
    seniority_level: SeniorityLevel
    key_requirements: List[str]
    created_at: datetime

class JobAnalyzer:
    """Analyzes job descriptions to extract key information."""
    
    def __init__(self):
        """Initialize the job analyzer with keyword dictionaries."""
        # Common technical skills and technologies
        self.technical_keywords = {
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node.js', 'express', 'django', 'flask', 'spring', 'sql', 'mysql', 
            'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'gcp', 'docker',
            'kubernetes', 'git', 'jenkins', 'ci/cd', 'rest', 'api', 'microservices',
            'html', 'css', 'bootstrap', 'sass', 'webpack', 'npm', 'yarn', 'linux',
            'bash', 'shell', 'agile', 'scrum', 'jira', 'confluence', 'terraform',
            'ansible', 'prometheus', 'grafana', 'elasticsearch', 'kafka', 'rabbitmq'
        }
        
        # Common soft skills
        self.soft_skills_keywords = {
            'communication', 'leadership', 'teamwork', 'collaboration', 'problem-solving',
            'analytical', 'creative', 'adaptable', 'flexible', 'organized', 'detail-oriented',
            'time management', 'project management', 'mentoring', 'coaching', 'presentation',
            'writing', 'documentation', 'research', 'innovation', 'strategic thinking'
        }
        
        # Seniority level indicators
        self.seniority_indicators = {
            'junior': {
                'keywords': {'junior', 'entry-level', 'graduate', 'new grad', 'associate', 
                           '0-2 years', '1-3 years', 'recent graduate', 'entry level'},
                'experience_patterns': [r'0[-\s]*2\s*years?', r'1[-\s]*3\s*years?', r'entry.?level']
            },
            'mid': {
                'keywords': {'mid-level', 'intermediate', 'experienced', '3-5 years', 
                           '2-4 years', '4-6 years', 'mid level'},
                'experience_patterns': [r'[23][-\s]*[456]\s*years?', r'3[-\s]*5\s*years?', 
                                      r'4[-\s]*6\s*years?', r'intermediate']
            },
            'senior': {
                'keywords': {'senior', 'sr.', 'lead', 'principal', 'staff', '5+ years',
                           '7+ years', '5-8 years', '6+ years', 'expert', 'advanced'},
                'experience_patterns': [r'[5-9]\+?\s*years?', r'[5-8][-\s]*[8-9]\s*years?',
                                      r'senior', r'lead', r'principal']
            },
            'lead': {
                'keywords': {'lead', 'principal', 'staff', 'architect', 'director', 
                           'manager', '10+ years', '8+ years', 'leadership'},
                'experience_patterns': [r'(?:8|9|10)\+?\s*years?', r'1[0-9]\+?\s*years?',
                                      r'architect', r'principal', r'director']
            }
        }
    
    def analyze_job_description(self, text: str) -> JobAnalysis:
        """
        Analyze a job description and extract key information.
        
        Args:
            text: The job description text
            
        Returns:
            JobAnalysis object with extracted information
            
        Raises:
            ValueError: If input is invalid
        """
        # Input validation
        if not text or not isinstance(text, str):
            raise ValueError("Job description must be a non-empty string")
        
        # Store original text before any processing
        original_text = text
        text = text.strip()
        if not text:
            raise ValueError("Job description text cannot be empty")
        
        if len(text) < 30:  # Reduced from 50 to 30
            raise ValueError("Job description is too short (minimum 30 characters required)")
        
        if len(text) > 50000:
            raise ValueError("Job description is too long (maximum 50,000 characters allowed)")
        
        # Check for common non-job-description content
        text_lower = text.lower()
        if self._is_likely_not_job_description(text_lower):
            raise ValueError("Text does not appear to be a job description")
        
        try:
            # Extract keywords
            extracted_keywords = self._extract_keywords(text_lower)
            
            # Categorize skills
            technical_skills = self._extract_technical_skills(text_lower)
            soft_skills = self._extract_soft_skills(text_lower)
            
            # Detect seniority level
            seniority_level = self._detect_seniority_level(text_lower)
            
            # Extract key requirements (sentences containing important keywords)
            key_requirements = self._extract_key_requirements(text)
            
            return JobAnalysis(
                id=str(uuid.uuid4()),
                original_text=original_text,  # Use original text with whitespace
                extracted_keywords=extracted_keywords,
                technical_skills=technical_skills,
                soft_skills=soft_skills,
                seniority_level=seniority_level,
                key_requirements=key_requirements,
                created_at=datetime.now()
            )
        
        except Exception as e:
            logger.error(f"Error analyzing job description: {str(e)}")
            raise ValueError(f"Failed to analyze job description: {str(e)}")
    
    def _is_likely_not_job_description(self, text: str) -> bool:
        """Check if text is likely not a job description."""
        # Check for common non-job-description patterns
        non_job_indicators = [
            'lorem ipsum',  # Placeholder text
            'test test test',  # Test content
            'hello world',  # Programming examples
            'this is a test',  # Test content
        ]
        
        for indicator in non_job_indicators:
            if indicator in text:
                return True
        
        # Check if text has job-related keywords
        job_keywords = [
            'position', 'role', 'job', 'career', 'opportunity', 'hiring',
            'candidate', 'applicant', 'experience', 'skills', 'requirements',
            'responsibilities', 'qualifications', 'company', 'team', 'work',
            'developer', 'engineer', 'analyst', 'manager', 'specialist',
            'looking for', 'seeking', 'needed', 'required', 'preferred'
        ]
        
        job_keyword_count = sum(1 for keyword in job_keywords if keyword in text)
        
        # If very few job-related keywords, likely not a job description
        # Reduced threshold from 3 to 2 to be less strict
        return job_keyword_count < 2
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract all relevant keywords from the text."""
        keywords = set()
        
        # Find technical keywords
        for keyword in self.technical_keywords:
            if keyword in text:
                keywords.add(keyword)
        
        # Find soft skills keywords
        for keyword in self.soft_skills_keywords:
            if keyword in text:
                keywords.add(keyword)
        
        # Find additional important terms using patterns
        # Look for degree requirements
        degree_pattern = r'\b(?:bachelor|master|phd|degree|bs|ms|ba|ma)\b'
        if re.search(degree_pattern, text):
            keywords.add('degree required')
        
        # Look for certification mentions
        cert_pattern = r'\b(?:certification|certified|certificate)\b'
        if re.search(cert_pattern, text):
            keywords.add('certification preferred')
        
        return sorted(list(keywords))
    
    def _extract_technical_skills(self, text: str) -> List[str]:
        """Extract technical skills from the text."""
        found_skills = []
        
        for skill in self.technical_keywords:
            if skill in text:
                found_skills.append(skill)
        
        return sorted(found_skills)
    
    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extract soft skills from the text."""
        found_skills = []
        
        for skill in self.soft_skills_keywords:
            if skill in text:
                found_skills.append(skill)
        
        return sorted(found_skills)
    
    def _detect_seniority_level(self, text: str) -> SeniorityLevel:
        """Detect the seniority level from job description text."""
        level_scores = {'junior': 0, 'mid': 0, 'senior': 0, 'lead': 0}
        all_indicators = []
        
        for level, indicators in self.seniority_indicators.items():
            # Check keyword matches
            for keyword in indicators['keywords']:
                if keyword in text:
                    level_scores[level] += 1
                    all_indicators.append(keyword)
            
            # Check pattern matches
            for pattern in indicators['experience_patterns']:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    level_scores[level] += len(matches)
                    all_indicators.extend(matches)
        
        # Determine the most likely level
        if not any(level_scores.values()):
            # No clear indicators, default to mid-level
            return SeniorityLevel(
                level='mid',
                confidence=0.3,
                indicators=['no clear indicators - defaulting to mid-level']
            )
        
        max_score = max(level_scores.values())
        detected_level = max(level_scores.keys(), key=lambda k: level_scores[k])
        
        # Calculate confidence based on score strength
        total_indicators = sum(level_scores.values())
        confidence = max_score / total_indicators if total_indicators > 0 else 0.0
        
        return SeniorityLevel(
            level=detected_level,
            confidence=min(confidence, 1.0),
            indicators=list(set(all_indicators))
        )
    
    def _extract_key_requirements(self, text: str) -> List[str]:
        """Extract key requirement sentences from the job description."""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        
        # Keywords that indicate important requirements
        requirement_indicators = {
            'required', 'must have', 'essential', 'mandatory', 'minimum',
            'preferred', 'desired', 'ideal', 'bonus', 'plus',
            'experience with', 'knowledge of', 'proficiency in', 'skilled in',
            'bachelor', 'master', 'degree', 'certification', 'years of experience'
        }
        
        key_requirements = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:  # Skip very short sentences
                continue
                
            sentence_lower = sentence.lower()
            
            # Check if sentence contains requirement indicators
            for indicator in requirement_indicators:
                if indicator in sentence_lower:
                    key_requirements.append(sentence)
                    break
        
        # Limit to most important requirements (top 10)
        return key_requirements[:10]