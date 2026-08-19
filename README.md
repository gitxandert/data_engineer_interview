# Data Ingestion Challenge

This challenge is designed to simulate a situation in which you are to make sense of new, miscellaneous data. **You are encouraged to use AI agents to help you with this task.** This is less a demonstration of your familiarity with database languages (e.g. SQL, Pandas, etc.) than it is an opportunity to showcase how you think, strategize, and organize when confronted with data from which you must extract meaningful information.

The data_ingestion directory contains **fake** medical record, pathology, radiology, and molecular data. Your task is to inspect this data, learn what it contains, and organize it meaningfully. The result should be a database (could be as simple as a re-organized directory structure) that enables you to systematically answer questions such as:

- What medical information do we have for the subjects represented in this directory?
- What combination of pathology, radiology, and molecular data does each patient have?
    - i.e. How many patients with just pathology vs. pathology + radiology, etc.
- What is the age range of patients with lung cancer?
- Which files in here are corrupted, missing important information, or generally unusable?

Consider the following:

- What are the best ways to consolidate the available data per patient?
- How can you extract data from the PDFs into a table?
- How do you know what information is important to document?
- How do you normalize data? What types of data should be normalized?
