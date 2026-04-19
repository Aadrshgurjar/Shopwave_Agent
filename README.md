# Shopwave

## Overview

Shopwave is an AI-powered customer support automation system for e-commerce companies. It uses advanced language models and agent-based architecture to intelligently process customer support tickets, make decisions on refunds, exchanges, warranties, and more, while ensuring compliance with business rules.

## Tech Stack

- **Language**: Python 3.14+
- **LLM**: Google Gemini (via google-genai SDK)
- **Frameworks**: CrewAI for agent orchestration
- **Libraries**:
  - pydantic: Data validation
  - tenacity: Retry logic
  - python-dotenv: Environment management
  - pandas/matplotlib: Data analysis and visualization
- **Data**: JSON files for customers, orders, products, tickets

## Agentic Workflow

Shopwave employs a multi-agent system where specialized agents handle different aspects of support ticket processing:

1. **SupportAgent**: Main orchestrator
2. **Decision Agent**: Makes initial LLM-based decisions
3. **Formatter Agent**: Formats responses
4. **Policy Engine**: Enforces business rules
5. **Retry Handler**: Manages API failures

## Project Working and Flowchart

### Workflow:

1. **Ticket Ingestion**: Load support tickets from JSON
2. **Context Building**: Gather customer, order, product data
3. **LLM Decision**: Use Gemini to analyze ticket and suggest action
4. **Business Rule Validation**: Override LLM if needed (e.g., safety rules)
5. **Action Execution**: Process refund, exchange, etc.
6. **Logging**: Record decisions and outcomes

### Flowchart (ASCII):

```
Ticket Received
      |
      v
Context Builder -> LLM Client -> Decision Agent
      |                |              |
      v                v              v
Business Rules -> Policy Engine -> Action Executor
      |                |              |
      v                v              v
   Logging ----------> Output --------> Resolution
```

## Challenges Faced

- **LLM Integration**: Handling API quotas, JSON parsing failures, network timeouts
- **Two-Layer Validation**: Balancing LLM intelligence with business rule safety
- **Fallback Mechanisms**: Ensuring system works when API fails
- **Data Safety**: Preventing unsafe operations like double refunds
- **Package Migration**: Updating from deprecated google.generativeai to google.genai

## Results

- **Accuracy**: High-confidence decisions with business rule overrides
- **Reliability**: Robust error handling and fallbacks
- **Scalability**: Processes multiple tickets concurrently
- **Compliance**: Ensures all actions follow e-commerce policies

## Features

- Intelligent ticket classification (refund, exchange, warranty, cancel, clarify)
- Customer context integration (tier, order history)
- Business rule enforcement
- Structured JSON output from LLM
- Comprehensive logging and error handling
- Data visualization with matplotlib
- Concurrent processing with asyncio
- **Web-based UI with Streamlit** for easy ticket management and analytics

## Final Output

Processed support tickets with:
- Action taken (refund, exchange, etc.)
- Confidence score
- Reason for decision
- Logs of the entire process
- Visual analytics dashboard

## Project Setup Instructions

### Prerequisites
- Python 3.14+
- Virtual environment (venv recommended)

### Installation

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd shopwave
   ```

2. Create virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create `.env` file:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

5. Run the application:
   ```bash
   python main.py


 6.  If main.py Show Error so 
 ```bash
 pip install dotenv 
  Then 
  python main.py


   ```

   Or run the Streamlit web interface:
   ```bash
   streamlit run streamlit_app.py
   ```

   7. If "streamlit run streamlit_app.py" do not work
 ```bash
 pip install streamlit
 pip install numpy

 Than
  streamlit run streamlit_app.py

### Troubleshooting

- **API Key Error**: Ensure GEMINI_API_KEY is set in .env
- **Module Not Found**: Run `pip install -r requirements.txt`
- **Quota Exceeded**: Wait for reset or upgrade API tier
