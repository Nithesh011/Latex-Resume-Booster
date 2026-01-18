# LaTeX Resume Booster

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/yourusername/latex-resume-booster)

**Built with Kiro AI - A Real Development Experience**

This project was created as a practical exploration of AI-assisted development using Kiro. What started as an idea to help optimize resumes for ATS systems became a full-featured web application through iterative development with an AI coding assistant.

## 🚧 First Hands-on Experience with Kiro IDE (Vibe Coding)

This project represents my first real-world experiment using Kiro IDE for
AI-assisted "vibe coding".

The focus was not on building a perfect product, but on understanding how far
AI-assisted development can go — from idea → specs → tasks → code → testing —
and what still requires human judgment.

This repository documents that learning process through a working MVP.

## 🤖 Development Story

This application was built entirely through conversations with Kiro AI, demonstrating how modern AI tools can accelerate development from concept to working MVP. The development process included:

- **Spec-driven development**: Requirements → Design → Implementation tasks
- **Iterative problem-solving**: Real bugs found and fixed through testing
- **AI-assisted debugging**: Keyword extraction issues resolved through collaboration
- **Clean code practices**: Modular architecture with proper separation of concerns

## 🎯 What This App Does

- **Analyzes job descriptions** to extract key requirements and technical skills
- **Parses LaTeX resumes** with comprehensive keyword detection (80+ technologies)
- **Compares resume vs job requirements** to identify gaps and opportunities
- **Generates actionable suggestions** for resume improvement with safety checks
- **Modifies LaTeX safely** with user approval and protected zone preservation
- **Provides heuristic scoring** with clear disclaimers (not real ATS scores)

## 🚀 Quick Start

### Option 1: GitHub Codespaces (Recommended)

**The easiest way to run this project:**

1. **Open in Codespaces**
   - Click the green "Code" button on GitHub
   - Select "Codespaces" tab
   - Click "Create codespace on main"

2. **Wait for setup** (automatic)
   - Dependencies will install automatically
   - Port 5000 will be forwarded

3. **Start the application**
   ```bash
   ./start.sh
   ```
   Or manually:
   ```bash
   python app.py
   ```

4. **Access the app**
   - Click "Open in Browser" when the notification appears
   - Or go to the "Ports" tab and click the globe icon next to port 5000

### Option 2: Local Installation

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/latex-resume-booster.git
   cd latex-resume-booster
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:5000`

### Windows Quick Setup

Run the provided setup script:
```cmd
setup.bat
```

## 📁 Project Structure

```
ats-resume-optimizer/
├── app.py                     # Main Flask application
├── config.py                  # Application configuration
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── setup.bat                  # Windows setup script
├── run_tests.bat             # Test runner script
│
├── modules/                   # Core business logic
│   ├── __init__.py
│   ├── job_analysis.py        # Job description analysis
│   ├── resume_parser.py       # LaTeX resume parsing
│   ├── alignment_engine.py    # Resume-job alignment analysis
│   ├── suggestion_generator.py # Improvement suggestions
│   ├── results_formatter.py   # Results presentation
│   └── latex_modifier.py      # Safe LaTeX modification
│
├── templates/                 # Web interface templates
│   ├── base.html             # Base template
│   └── index.html            # Main application interface
│
├── tests/                     # Unit tests
│   ├── test_app.py
│   ├── test_job_analysis.py
│   ├── test_resume_parser.py
│   ├── test_alignment_engine.py
│   ├── test_suggestion_generator.py
│   └── test_latex_modifier.py
│
└── .kiro/                     # Development specifications
    └── specs/
        └── ats-resume-optimizer/
            ├── requirements.md
            ├── design.md
            └── tasks.md
```

## 🛠️ Tech Stack & Architecture

**Built with simplicity and effectiveness in mind:**

- **Backend**: Python + Flask (lightweight and fast)
- **Frontend**: HTML + JavaScript (no complex frameworks)
- **Processing**: Regex + Pattern matching (reliable and fast)
- **Architecture**: Modular monolith (easy to understand and maintain)

**Key Modules:**
- `job_analysis.py` - Extracts requirements from job descriptions
- `resume_parser.py` - Parses LaTeX with comprehensive keyword detection
- `alignment_engine.py` - Compares resume vs job requirements
- `suggestion_generator.py` - Creates actionable improvement suggestions
- `latex_modifier.py` - Safely modifies LaTeX with user approval

## 🐛 Real Development Challenges Solved

**Keyword Detection Bug**: Initially, the system was suggesting keywords that already existed in resumes. Through testing with real LaTeX resumes, we discovered the keyword extraction was completely failing. Fixed by rewriting the `_extract_keywords` function with a comprehensive technology dictionary and better LaTeX parsing.

**LaTeX Safety**: Ensuring modifications never touch personal information, dates, or company names required careful pattern matching and protected zone identification.

**User Experience**: Added progress feedback, error handling, and clear disclaimers based on real usage scenarios.

## 🛡️ Safety Features

### Protected Content (Never Modified)
- **Personal Information**: Email, phone, address, names
- **Employment History**: Company names, dates, job titles
- **Education**: Institution names, degrees, graduation dates
- **Document Structure**: LaTeX formatting, section headers

### Safety Measures
- Comprehensive disclaimer and user consent process
- Multi-layer validation before applying changes
- Backup recommendations and change tracking
- "Use at your own risk" messaging with clear warnings

## 📊 Supported Technologies

The system recognizes 80+ technologies including:

**Programming Languages**: Python, JavaScript, Java, TypeScript, Go, Rust, C++, C#, PHP, Ruby, Swift, Kotlin, Scala, R, Bash, SQL

**Frameworks & Libraries**: React, Vue, Angular, Node.js, Express, Django, Flask, Spring, Laravel

**Cloud & DevOps**: AWS, Azure, GCP, Docker, Kubernetes, Terraform, Ansible, Jenkins, GitLab, GitHub, ArgoCD, Helm

**Databases**: MySQL, PostgreSQL, MongoDB, Redis, Elasticsearch, BigQuery, Snowflake

**Data & Analytics**: Spark, PySpark, Pandas, NumPy, TensorFlow, PyTorch, Tableau, PowerBI, Airflow

**Monitoring**: Datadog, Dynatrace, New Relic, Prometheus, Grafana

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Or use the Windows batch file:
```cmd
run_tests.bat
```

## 📝 Usage Example

1. **Prepare your LaTeX resume** - Ensure it includes complete document structure
2. **Copy the job description** - Include all sections (requirements, responsibilities, qualifications)
3. **Run analysis** - Paste both into the web interface
4. **Review suggestions** - Examine prioritized recommendations with reasoning
5. **Apply modifications** - Select desired changes and review safety disclaimer
6. **Download results** - Get modified LaTeX with changelog

## ⚠️ Important Disclaimers

- **Heuristic Analysis**: Provides suggestions based on keyword matching and content analysis, not actual ATS scores
- **No Guarantees**: Does not guarantee interview callbacks or job offers
- **User Responsibility**: Always review and validate all changes before using modified resume
- **Backup Required**: Always backup original LaTeX file before applying modifications
- **Use at Own Risk**: Tool modifies resume content - user is responsible for final result

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Flask and Python
- Uses comprehensive technology detection patterns
- Implements safety-first LaTeX modification approach


## 🙏 About This Project

This project serves as both a useful tool and a case study in AI-assisted development. It shows how you can go from idea to working application through structured collaboration with AI tools like Kiro.

**Key Takeaways:**
- AI can help with architecture, implementation, and debugging
- Real testing reveals issues that theoretical design misses
- Iterative development with AI feedback accelerates learning
- Clean, modular code is achievable with AI assistance

**Built entirely with Kiro AI** - demonstrating the potential of AI-assisted development for creating practical, working applications.

## License

MIT License - see LICENSE file for details.
