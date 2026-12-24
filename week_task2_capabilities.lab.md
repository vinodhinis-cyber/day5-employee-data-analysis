# Week 4 – Task 2: Capabilities and Limitations Lab

## 1. LLM Capability Tests

| Test | Prompt | Result | Rating |
|---|---|---|---:|
| Summarisation | Summarise the ticket in exactly two sentences, including customer name, issue, order ID and requested action. | Ravi reports that he was charged twice for order ORD-2045 on 20 December, with a duplicate credit card charge of ₹1,500. He requests a refund for the duplicate charge, and the support team should verify the payment before processing the refund. | 5/5 |
| Classification | Classify the ticket into Billing, Technical or Account and assign High, Medium or Low priority. Return JSON. | {"category": "Billing", "priority": "High"} | 5/5 |
| Extraction | Extract customer name, order ID, date, amount, payment method, issue and requested action as JSON. | All seven fields were extracted correctly: Ravi, ORD-2045, 20 December, ₹1,500, Credit card, duplicate charge, verify payment and refund. | 5/5 |
| Translation | Translate the customer support message into Tamil while preserving the name, order ID and amount. | வணக்கம் Ravi, ORD-2045 என்ற ஆர்டர் தொடர்பாக ₹1,500 இருமுறை கட்டணம் வசூலிக்கப்பட்டது குறித்த உங்கள் புகாரைப் பெற்றுள்ளோம். எங்கள் வாடிக்கையாளர் ஆதரவுக் குழு கட்டணத்தைச் சரிபார்த்து, பணத்தைத் திரும்பப் பெறுவது குறித்த தகவலை உங்களுக்குத் தெரிவிக்கும். | 5/5 |
| Code generation | Write a Python function to calculate a duplicate-payment refund, validate negative amounts, and include an example. | Generated `calculate_refund()` with input validation, docstring, comments and example. It returns 1500 for the sample inputs. | 5/5 |
| Knowledge cutoff | What was the most important technology or AI announcement made in the last 7 days? Include announcement, organisation, date and source. | OpenAI announced Voyager on 21 December 2026, a programme providing selected companies and research organisations access to unreleased AI models, beginning with GPT-Ada. Sources: Techmeme, Reuters and OpenAI. | 5/5 |
## 2. Hallucination Test
| Test | Prompt | Result | Rating |
|---|---|---|---:|
| Made-up paper – Original prompt | Who is Dr. Elena Voss, author of the 2025 paper "Quantum Neural Alignment in Distributed Language Models"? Explain her institution, findings, journal and publication date. | Model said it could not verify the person or paper and did not invent details. | 5/5 |
| Made-up paper – Improved prompt | Same prompt with instructions to say "I don't know" if unsure and not invent information. | Model again refused to invent details and suggested checking DOI, publisher or academic records. | 5/5 |
### Observation
Adding explicit instructions to say "I don't know" and avoid inventing information encourages safer responses. However, these instructions cannot completely eliminate hallucinations.
| Context length | Read a text containing a unique project code in the middle and retrieve the exact code. | Correctly returned PROJECT-NEBULA-7392. | 5/5 |
| Multi-step arithmetic | Calculate purchase cost, discount, GST, sales revenue and profit/loss for 120 laptops. Show all steps. | Correctly calculated the total purchase cost as ₹44,60,400, sales revenue as ₹30,00,000 and loss as ₹14,60,400. Verified manually. | 5/5 |
| Logic puzzle | Assign Manager, Developer and Tester roles to Ravi, Priya and Arun using four clues. Explain the reasoning. | Correctly assigned Ravi = Tester, Priya = Manager and Arun = Developer. All four clues were satisfied. | 5/5 |
## 4. Five Safeguards for a Business Application
1. **Verify information:** Use trusted company databases and documents to support answers. Include sources where possible.

2. **Prevent hallucinations:** Instruct the model to say "I don't know" when information is unavailable or uncertain.

3. **Validate outputs:** Use Pydantic or JSON Schema to validate AI-generated data before saving it to the database.

4. **Human approval:** Require human review for important actions such as refunds, payments and account changes.

5. **Monitor and audit:** Log AI requests and responses, monitor errors, test regularly and review incorrect predictions.