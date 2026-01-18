"""
ATS Resume Optimizer - Main Flask Application
A web application that analyzes job descriptions and LaTeX resumes 
to provide actionable suggestions for improving resume effectiveness.
"""

from flask import Flask, render_template, request, jsonify
import logging
import os
from modules.job_analysis import JobAnalyzer
from modules.resume_parser import parse_latex_resume, LaTeXParseError
from modules.alignment_engine import AlignmentEngine
from modules.suggestion_generator import SuggestionGenerator
from modules.results_formatter import ResultsFormatter
from modules.latex_modifier import LaTeXModifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Initialize analyzers
job_analyzer = JobAnalyzer()
alignment_engine = AlignmentEngine()
suggestion_generator = SuggestionGenerator()
results_formatter = ResultsFormatter()
latex_modifier = LaTeXModifier()

@app.route('/')
def index():
    """Main page with two-step interface for LaTeX resume and job description input."""
    return render_template('index.html')



@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze resume against job description and return suggestions."""
    try:
        # Handle JSON parsing errors
        try:
            data = request.get_json()
        except Exception as e:
            logger.warning(f"JSON parsing error: {str(e)}")
            return jsonify({
                'error': 'Invalid request format. Please send valid JSON data.'
            }), 400
        
        if data is None:
            return jsonify({
                'error': 'Invalid request format. Please send JSON data.'
            }), 400
        
        # Check if data is an empty dict or doesn't have required fields
        latex_resume = data.get('latex_resume', '').strip()
        job_description = data.get('job_description', '').strip()
        
        # Basic input validation - check for latex_resume first
        if not latex_resume:
            return jsonify({
                'error': 'LaTeX resume code is required. Please paste your resume code.'
            }), 400
            
        if not job_description:
            return jsonify({
                'error': 'Job description is required. Please paste the complete job posting.'
            }), 400
        
        # Length validation
        if len(latex_resume) > 100000:
            return jsonify({
                'error': 'LaTeX resume is too long (maximum 100,000 characters allowed).'
            }), 400
            
        if len(job_description) > 50000:
            return jsonify({
                'error': 'Job description is too long (maximum 50,000 characters allowed).'
            }), 400
        
        # Analyze job description
        logger.info("Starting job description analysis")
        job_analysis = job_analyzer.analyze_job_description(job_description)
        
        # Parse LaTeX resume
        logger.info("Starting LaTeX resume parsing")
        try:
            parsed_resume = parse_latex_resume(latex_resume)
        except LaTeXParseError as e:
            logger.warning(f"LaTeX parsing error: {str(e)}")
            error_message = f'LaTeX parsing failed: {str(e)}'
            
            # Provide specific help based on error type
            if 'documentclass' in str(e).lower():
                help_message = 'Make sure your LaTeX code starts with \\documentclass{article} or similar.'
            elif 'begin{document}' in str(e).lower():
                help_message = 'Ensure your LaTeX includes \\begin{document} and \\end{document}.'
            elif 'section' in str(e).lower():
                help_message = 'Check that all \\section commands are properly formatted.'
            else:
                help_message = 'Please verify your LaTeX syntax. Try using a simpler template or removing complex formatting.'
            
            return jsonify({
                'error': error_message,
                'error_type': 'latex_parse_error',
                'help': help_message,
                'suggestions': [
                    'Verify your LaTeX document structure is complete',
                    'Check for unmatched braces { } or brackets [ ]',
                    'Try removing complex formatting and focus on content',
                    'Consider using a simpler LaTeX template'
                ]
            }), 400
        
        # Perform alignment analysis
        logger.info("Starting alignment analysis")
        alignment_result = alignment_engine.calculate_alignment(parsed_resume, job_analysis)
        
        # Generate suggestions
        logger.info("Generating improvement suggestions")
        suggestions = suggestion_generator.generate_suggestions(alignment_result, parsed_resume, job_analysis)
        
        # Format results for presentation
        logger.info("Formatting results for presentation")
        formatted_results = results_formatter.format_complete_results(
            alignment_result, suggestions, parsed_resume, job_analysis
        )
        
        # Return formatted JSON response
        return jsonify(results_formatter.format_for_json_response(formatted_results))
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        error_message = str(e)
        
        # Provide specific help based on error content
        if 'job description' in error_message.lower():
            help_message = 'Please provide a complete job description with requirements, responsibilities, and qualifications.'
            suggestions = [
                'Include the full job posting, not just a summary',
                'Copy all sections from the original job listing',
                'Make sure to include required and preferred qualifications'
            ]
        elif 'resume' in error_message.lower():
            help_message = 'Please check your LaTeX resume format and content.'
            suggestions = [
                'Ensure complete LaTeX document structure',
                'Include all major resume sections',
                'Verify proper LaTeX syntax'
            ]
        else:
            help_message = 'Please check your input and try again.'
            suggestions = [
                'Verify both resume and job description are complete',
                'Check for proper formatting',
                'Try with simpler content if issues persist'
            ]
        
        return jsonify({
            'error': error_message,
            'error_type': 'validation_error',
            'help': help_message,
            'suggestions': suggestions
        }), 400
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({
            'error': 'An unexpected error occurred during analysis. Please try again.',
            'error_type': 'analysis_error',
            'help': 'If the problem persists, try with a different job description or simpler LaTeX format.',
            'suggestions': [
                'Refresh the page and try again',
                'Check that your inputs are properly formatted',
                'Try with a simpler LaTeX resume template',
                'Ensure the job description is complete and detailed'
            ]
        }), 500

@app.route('/apply-suggestions', methods=['POST'])
def apply_suggestions():
    """Apply selected suggestions to LaTeX resume code."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Invalid request format'}), 400
        
        original_latex = data.get('original_latex', '').strip()
        selected_suggestions = data.get('selected_suggestions', [])
        job_description = data.get('job_description', '').strip()
        
        if not original_latex:
            return jsonify({'error': 'Original LaTeX code is required'}), 400
        
        if not selected_suggestions:
            return jsonify({'error': 'No suggestions selected'}), 400
        
        # Re-parse the resume and job for context
        logger.info("Re-parsing resume and job for LaTeX modification")
        parsed_resume = parse_latex_resume(original_latex)
        job_analysis = job_analyzer.analyze_job_description(job_description)
        alignment_result = alignment_engine.calculate_alignment(parsed_resume, job_analysis)
        
        # Convert suggestion dictionaries back to Suggestion objects
        from modules.suggestion_generator import Suggestion, SuggestionType
        suggestion_objects = []
        
        logger.info(f"DEBUG: Processing {len(selected_suggestions)} selected suggestions")
        
        for i, suggestion_data in enumerate(selected_suggestions):
            logger.info(f"DEBUG: Suggestion {i+1} data structure:")
            logger.info(f"  ID: {suggestion_data.get('id')}")
            logger.info(f"  Type: {suggestion_data.get('type')}")
            logger.info(f"  Has examples: {suggestion_data.get('has_examples')}")
            logger.info(f"  Examples structure: {suggestion_data.get('examples')}")
            
            before_example = None
            after_example = None
            
            # Extract examples from the suggestion data structure
            if suggestion_data.get('examples'):
                examples = suggestion_data['examples']
                if 'before' in examples and examples['before'] and examples['before'] != 'None':
                    before_example = examples['before'].get('text', examples['before'].get('display_text'))
                if 'after' in examples and examples['after'] and examples['after'] != 'None':
                    after_example = examples['after'].get('text', examples['after'].get('display_text'))
            
            # Handle cases where the text might be the string 'None' instead of actual None
            if before_example == 'None' or before_example == '':
                before_example = None
            if after_example == 'None' or after_example == '':
                after_example = None
            
            # For MISSING_KEYWORD suggestions, generate examples if missing
            if suggestion_data['type'] == 'missing_keyword' and not after_example:
                # Extract keyword from title like "Add 'Python' to your resume"
                import re
                title = suggestion_data.get('title', '')
                keyword_match = re.search(r"Add '([^']+)' to", title)
                if keyword_match:
                    keyword = keyword_match.group(1)
                    section = suggestion_data.get('section_affected', 'skills')
                    if section.lower() == 'skills':
                        after_example = f"Technical Skills: Python, JavaScript, {keyword}, SQL, Git"
                    else:
                        after_example = f"Developed applications using {keyword} and related technologies"
                    logger.info(f"🔍 DEBUG: Generated after_example for keyword '{keyword}': '{after_example}'")
            
            logger.info(f"  Extracted before_example: '{before_example}'")
            logger.info(f"  Extracted after_example: '{after_example}'")
            
            suggestion = Suggestion(
                id=suggestion_data['id'],
                type=SuggestionType(suggestion_data['type']),
                priority=suggestion_data['priority'],
                title=suggestion_data['title'],
                description=suggestion_data['description'],
                reasoning=suggestion_data['reasoning'],
                before_example=before_example,
                after_example=after_example,
                section_affected=suggestion_data['section_affected'],
                impact_score=suggestion_data['impact_score']
            )
            suggestion_objects.append(suggestion)
        
        # Create modifications from suggestions
        logger.info(f"Creating modifications for {len(suggestion_objects)} suggestions")
        modifications = latex_modifier.create_modifications_from_suggestions(
            suggestion_objects, 
            original_latex, 
            parsed_resume,
            alignment_result.protected_zones
        )
        
        # Apply modifications
        logger.info(f"Applying {len(modifications)} modifications")
        modification_result = latex_modifier.apply_modifications(original_latex, modifications)
        
        # Validate LaTeX structure
        is_valid, validation_issues = latex_modifier.validate_latex_structure(modification_result.modified_latex)
        
        if not is_valid:
            logger.warning(f"LaTeX validation issues: {validation_issues}")
            modification_result.warnings.extend([f"LaTeX validation: {issue}" for issue in validation_issues])
        
        return jsonify({
            'success': modification_result.success,
            'modified_latex': modification_result.modified_latex,
            'formatted_latex': modification_result.formatted_latex,
            'applied_count': len(modification_result.applied_modifications),
            'skipped_count': len(modification_result.skipped_modifications),
            'modification_summary': modification_result.modification_summary,
            'detailed_changelog': modification_result.detailed_changelog,
            'suggested_filename': modification_result.suggested_filename,
            'warnings': modification_result.warnings,
            'latex_valid': is_valid,
            'validation_issues': validation_issues if not is_valid else []
        })
        
    except Exception as e:
        logger.error(f"Error applying suggestions: {str(e)}")
        return jsonify({
            'error': f'Failed to apply suggestions: {str(e)}',
            'success': False
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)