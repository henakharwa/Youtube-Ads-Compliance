# YouTube Ads Compliance Analyzer

An AI-powered compliance analysis system that automatically evaluates
YouTube advertisements for policy violations using Large Language Models
(LLMs).\
The system analyzes advertisement transcripts, identifies potential
compliance risks, and generates structured compliance reports.

This project is designed to help organizations ensure that video
advertisements comply with advertising regulations, platform policies,
and brand safety standards.

The system runs locally and can also be deployed on **Microsoft Azure**
for scalable AI-powered compliance analysis.

------------------------------------------------------------------------

# Project Overview

Modern advertising platforms must ensure that video content complies
with regulatory guidelines and platform policies. Manual review is
expensive and inconsistent.

This project builds an **AI-powered compliance pipeline** that:

-   Processes advertisement video transcripts
-   Uses LLM reasoning to evaluate compliance
-   Detects potential policy violations
-   Generates structured compliance reports
-   Supports **cloud deployment on Azure for scalable inference**

------------------------------------------------------------------------

# Key Features

-   AI-powered compliance analysis for video advertisements\
-   Transcript-based policy evaluation using LLMs\
-   Structured compliance decision outputs\
-   Modular compliance QA pipeline architecture\
-   Debug logs and traceable compliance reasoning\
-   Local execution and Azure cloud deployment support

------------------------------------------------------------------------

# System Architecture

    YouTube Video / Ad Content
               │
               ▼
       Transcript Processing
               │
               ▼
       Compliance QA Pipeline
               │
               ▼
       LLM Compliance Reasoning
               │
               ▼
       Structured Compliance Report
               │
               ▼
    Azure Deployment / API Endpoint

------------------------------------------------------------------------

# Azure Integration

This project supports deployment on **Microsoft Azure** for scalable AI
inference and compliance processing.

Azure services used in this project include:

### Azure OpenAI Service

Used for LLM-based compliance reasoning.

Capabilities: - Policy violation reasoning - Compliance classification -
Natural language analysis

------------------------------------------------------------------------

### Azure App Service / Azure Container Apps

Used for hosting the compliance analysis service.

Capabilities: - Deploy the Python application - Expose REST API
endpoints - Scalable cloud infrastructure

------------------------------------------------------------------------

### Azure Storage (Optional)

Used for storing: - video transcripts - compliance reports -
intermediate logs

------------------------------------------------------------------------

### Azure Key Vault (Recommended)

Used for securely managing: - API keys - secrets - environment
configuration

------------------------------------------------------------------------

# Repository Structure

    ComplianceQAPipeline/
    │
    ├── main.py                     # Entry point for compliance pipeline
    ├── pyproject.toml              # Python dependency configuration
    ├── uv.lock                     # Dependency lock file
    ├── debug_vi_index.json         # Debug violation index logs
    ├── README.md                   # Project documentation
    │
    └── modules/                    # Compliance pipeline modules

------------------------------------------------------------------------

# Installation

## 1 Clone the repository

``` bash
git clone https://github.com/henakharwa/Youtube-Ads-Compliance.git
cd Youtube-Ads-Compliance
```

------------------------------------------------------------------------

## 2 Create a virtual environment

``` bash
python -m venv .venv
```

Activate it

Windows

``` bash
.venv\Scripts\activate
```

Mac/Linux

``` bash
source .venv/bin/activate
```

------------------------------------------------------------------------

## 3 Install dependencies

If using pip:

``` bash
pip install -r requirements.txt
```

If using uv:

``` bash
uv sync
```

------------------------------------------------------------------------

# Environment Variables

Create a `.env` file in the root directory.

Example:

    # Azure OpenAI configuration
    AZURE_OPENAI_ENDPOINT=https://your-openai-resource.openai.azure.com/
    AZURE_OPENAI_API_KEY=your_azure_openai_api_key
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
    AZURE_OPENAI_API_VERSION=2024-02-15-preview

    # Model configuration
    MODEL_NAME=gpt-4

    # Optional Azure services

    AZURE_STORAGE_CONNECTION_STRING=your_storage_connection_string
    AZURE_STORAGE_CONTAINER=your_container_name

    # Logging configuration
    LOG_LEVEL=INFO

Important: `.env` must never be committed to GitHub.

Ensure `.env` is included in `.gitignore`.

------------------------------------------------------------------------

# Running the Project Locally

Run the compliance pipeline using:

``` bash
python main.py
```

The system will:

1 Load advertisement transcript data\
2 Analyze the content using LLM reasoning\
3 Detect potential compliance violations\
4 Generate structured compliance results

------------------------------------------------------------------------

# Azure Deployment

Typical Azure deployment flow:

1 Build the application container 2 Push container to Azure Container
Registry 3 Deploy container using Azure App Service or Container Apps 4
Configure environment variables in Azure 5 Expose API endpoints

Example workflow:

    Local Development
            │
            ▼
    Docker Container
            │
            ▼
    Azure Container Registry
            │
            ▼
    Azure App Service / Container Apps
            │
            ▼
    Public Compliance API Endpoint

------------------------------------------------------------------------

# Example Compliance Output

Example result produced by the system:

    Ad Content:
    "Lose weight fast with our miracle supplement!"

    Compliance Decision:
    ⚠ Potential violation detected

    Reason:
    The advertisement contains exaggerated health claims which may violate advertising standards.

------------------------------------------------------------------------

# Technologies Used

-   Python
-   Large Language Models (LLMs)
-   Azure OpenAI Service
-   Natural Language Processing
-   Compliance QA Pipeline
-   Azure Cloud Infrastructure

------------------------------------------------------------------------

# Future Improvements

Planned enhancements:

-   Direct YouTube video ingestion
-   Speech-to-text transcript generation
-   Multi-policy compliance frameworks
-   Compliance dashboard UI
-   Batch processing for large ad libraries
-   Integration with moderation workflows

------------------------------------------------------------------------

# Author

**Hena Kharwa**\

GitHub\
https://github.com/henakharwa
