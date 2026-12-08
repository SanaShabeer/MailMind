\# MailMind – AI-Powered Gmail Assistant



MailMind is an AI-powered email management assistant built with Python, Streamlit, and Google's Gemini API. It helps users understand and organize their inbox by analyzing emails, identifying important information, and generating suggested replies.



\## Features



\- \*\*Email Retrieval:\*\* Connects to Gmail and retrieves up to 50 inbox emails.

\- \*\*Email Classification:\*\* Categorizes emails into Work, Personal, Promotions, and Spam.

\- \*\*Urgency Detection:\*\* Identifies emails as High, Medium, or Low priority.

\- \*\*Reply Detection:\*\* Determines whether an email requires a response.

\- \*\*Deadline Extraction:\*\* Identifies important dates and deadlines mentioned in emails.

\- \*\*AI Reply Suggestions:\*\* Generates contextual reply suggestions without sending emails.

\- \*\*Interactive Dashboard:\*\* Displays email statistics, category distribution, urgency charts, and an email overview.

\- \*\*AI Chat Assistant:\*\* Allows users to ask questions about their emails using natural language.



\## Technology Stack



| Component | Technology |

|---|---|

| Programming Language | Python |

| User Interface | Streamlit |

| LLM | Google Gemini |

| AI Integration | Gemini API and Function Calling |

| Email Integration | Gmail API |

| Authentication | Google OAuth 2.0 |

| Data Processing | Pandas |

| Data Visualization | Plotly |



\## Architecture and Workflow



1\. \*\*Gmail Authentication:\*\* The application connects to the user's Gmail account through Google OAuth 2.0.

2\. \*\*Email Retrieval:\*\* It retrieves inbox emails using the Gmail API.

3\. \*\*Email Processing:\*\* Python functions clean and process the retrieved email content.

4\. \*\*AI Analysis:\*\* Gemini analyzes email content to identify categories, urgency, reply requirements, and deadlines.

5\. \*\*Tool Calling:\*\* Based on the user's request, Gemini selects and invokes relevant Python functions.

6\. \*\*Dashboard and Responses:\*\* Streamlit displays email insights, visualizations, and AI-generated responses.



\## Project Structure



```text

MailMind/

│

├── agent.py          # Gemini-powered AI agent and function calling

├── app.py            # Streamlit dashboard and chat interface

├── gmail\_service.py  # Gmail API authentication and email retrieval

├── tools.py          # Email processing and AI-supporting functions

├── README.md         # Project documentation

├── requirements.txt  # Python dependencies

├── .env.example      # Environment variable template

└── .gitignore        # Excludes credentials and local files

```



\## Installation and Setup



\### Prerequisites



\- Python installed on your system

\- A Google account with Gmail

\- A Google Gemini API key

\- A Google Cloud project with the Gmail API enabled



\### 1. Clone the repository



```bash

git clone https://github.com/SanaShabeer/MailMind.git

cd MailMind

```



\### 2. Create and activate a virtual environment



\*\*Windows:\*\*



```bash

python -m venv venv

venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure the Gemini API key



Create a `.env` file in the project root using `.env.example` as a template.



Add your Gemini API key:



```env

GEMINI\_API\_KEY=your\_gemini\_api\_key

```



Get an API key from \[Google AI Studio](https://aistudio.google.com/).



\### 5. Configure Gmail API authentication



1\. Open the \[Google Cloud Console](https://console.cloud.google.com/).

2\. Create or select a Google Cloud project.

3\. Enable the Gmail API.

4\. Configure the OAuth consent screen as required.

5\. Create an OAuth Client ID with the \*\*Desktop app\*\* application type.

6\. Download the OAuth client JSON file.

7\. Rename it to `credentials.json` and place it in the project root.



On the first run, Google will open a browser window for account authorization. After successful authentication, a `token.json` file is generated locally for subsequent access.



\### 6. Run the application



```bash

streamlit run app.py

```



The Streamlit application will open in your browser.



\## Security and Privacy



\- API keys are stored in a local `.env` file.

\- Gmail authentication uses OAuth 2.0.

\- Gmail access is configured with read-only permission.

\- OAuth credentials and generated access tokens must never be uploaded to GitHub.

\- Email data should be handled carefully and should not be shared publicly.



\## Limitations



\- The application currently retrieves a maximum of 50 inbox emails.

\- AI responses depend on Gemini API availability and usage limits.

\- Reply suggestions are generated for user review; the application does not send emails automatically.

\- Gmail authentication and API configuration are required to access a personal inbox.



\## Project Purpose



This project was developed to explore practical applications of Large Language Models, AI agents, function calling, API integration, and workflow automation.

