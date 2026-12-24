import tiktoken

# Use the cl100k_base tokenizer
encoding = tiktoken.get_encoding("cl100k_base")

# Five sample texts
texts = {
    "Sentence": (
        "Python is a popular programming language used for data science "
        "and artificial intelligence."
    ),
    "Paragraph": """
    Python is widely used in data engineering and machine learning.
    It provides libraries for data cleaning, analysis, visualization,
    and model development. Developers use Python to automate tasks,
    process large datasets, and build applications. Its simple syntax
    makes it suitable for beginners as well as experienced programmers.
    """,
    "Page": """
    Data engineering is the process of collecting, storing, processing,
    and managing data so that organizations can use it effectively.
    Companies generate large amounts of data every day from websites,
    mobile applications, business transactions, sensors, and databases.
    Data engineers build systems that collect and organize this information.

    Python is one of the most popular programming languages used in data
    engineering. It provides many useful libraries for data processing.
    Pandas is used to clean, transform, and analyze structured data.
    NumPy supports mathematical and numerical operations. Matplotlib
    helps developers create charts and visualizations to understand data.

    A data pipeline is a series of steps that moves data from a source
    to a destination. Data may come from CSV files, databases, APIs,
    or cloud storage services. First, the pipeline extracts information
    from different sources. Next, it transforms the information by
    removing errors, handling missing values, and changing data formats.
    Finally, it loads the processed information into a database or
    data warehouse. This process is commonly called ETL.

    Databases are important in data engineering because they store
    organized information. SQL is widely used to retrieve, insert,
    update, and delete records. PostgreSQL and MySQL are examples of
    relational database systems. Data engineers use queries to filter
    records, join tables, and calculate useful business information.

    Cloud computing has changed how organizations manage data.
    Platforms such as AWS, Microsoft Azure, and Google Cloud provide
    storage, databases, and computing resources. These services help
    organizations process large datasets without maintaining all
    infrastructure on their own. Cloud platforms can also scale resources
    when data processing requirements increase.

    Data quality is another important part of data engineering.
    Incorrect, incomplete, or duplicated records can produce misleading
    results. Data validation checks whether information follows expected
    rules. Data cleaning helps correct problems before analysis.
    Reliable data makes reporting and machine learning more accurate.

    Machine learning uses prepared datasets to train models and make
    predictions. Data engineers prepare the datasets, while data
    scientists develop and evaluate machine learning models. Both roles
    work together to build useful data-driven applications.

    In conclusion, data engineering provides the foundation for modern
    data analytics and artificial intelligence. Good data pipelines,
    reliable databases, and proper data quality practices help
    organizations make better decisions using information.
    """,
    "JSON": """
    {
        "employee_id": 101,
        "name": "Arun",
        "department": "Data Engineering",
        "skills": ["Python", "SQL", "Pandas"],
        "experience": 3,
        "location": "Chennai",
        "active": true
    }
    """,
    "Tamil Sentence": "வணக்கம்! நான் பைத்தான் நிரலாக்க மொழியை கற்றுக்கொள்கிறேன்.",
}

print("TOKEN COUNT AND WORD RATIO")
print("-" * 65)

for name, text in texts.items():
    tokens = encoding.encode(text)
    word_count = len(text.split())
    token_count = len(tokens)

    words_per_token = word_count / token_count

    print(f"\n{name}")
    print(f"Words: {word_count}")
    print(f"Tokens: {token_count}")
    print(f"Words per token: {words_per_token:.3f}")


# Cost estimation function
def estimate_cost(input_tokens, output_tokens, price_in, price_out):
    input_cost = (input_tokens / 1_000_000) * price_in
    output_cost = (output_tokens / 1_000_000) * price_out
    return input_cost + output_cost


# Monthly chatbot usage
chats_per_day = 1000
days_per_month = 30
input_tokens_per_chat = 1500
output_tokens_per_chat = 400

monthly_input_tokens = chats_per_day * days_per_month * input_tokens_per_chat
monthly_output_tokens = chats_per_day * days_per_month * output_tokens_per_chat

# Illustrative sample prices per 1 million tokens (USD)
price_in = 0.50
price_out = 1.50

monthly_cost = estimate_cost(
    monthly_input_tokens, monthly_output_tokens, price_in, price_out
)

print("\nMONTHLY CHATBOT COST")
print("-" * 65)
print(f"Monthly input tokens: {monthly_input_tokens:,}")
print(f"Monthly output tokens: {monthly_output_tokens:,}")
print(f"Estimated monthly cost: ${monthly_cost:.2f}")


# Context window comparison
print("\nCONTEXT WINDOW CHECK")
print("-" * 65)

for name, text in texts.items():
    token_count = len(encoding.encode(text))

    fits_8k = token_count <= 8000
    fits_128k = token_count <= 128000

    print(f"{name}: {token_count} tokens")
    print(f"Fits 8K context: {fits_8k}")
    print(f"Fits 128K context: {fits_128k}")


# Bonus: Compare two tokenizers
print("\nBONUS: TOKENIZER COMPARISON")
print("-" * 65)

sample_sentence = "நான் பைத்தான் மொழியை பயன்படுத்தி தரவுகளை பகுப்பாய்வு செய்கிறேன்."

encoding_1 = tiktoken.get_encoding("cl100k_base")
encoding_2 = tiktoken.get_encoding("o200k_base")

print("Sentence:", sample_sentence)
print("cl100k_base tokens:", len(encoding_1.encode(sample_sentence)))
print("o200k_base tokens:", len(encoding_2.encode(sample_sentence)))
