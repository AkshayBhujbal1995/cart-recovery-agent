# 📊 Simple Guide: Tracking Sales Success with MLflow

If you are not a "tech person," think of **MLflow** as your **Smart Business Diary**. 

It keeps a record of every batch of calls Tina makes, how many people she talked to, and how much money she potentially saved for your store.

---

## 🧐 What is MLflow?
Imagine if every time you sent a salesperson out, they wrote down a report:
- "Today I called 50 people."
- "10 people were very interested (Hot Leads)."
- "The average conversation lasted 3 minutes."

**MLflow** is the digital version of that report. It automatically organizes these stats so you can see if your sales are getting better over time.

---

## 🚀 How to Open the "Scoreboard"
To see your results, ensure the program is running and go to this link in your web browser:
👉 **[http://127.0.0.1:5005](http://127.0.0.1:5005)**

---

## 🧭 Your Dashboard Tour
When you are in the MLflow dashboard, you will see four main tabs at the top of your experiment. Here is a simple breakdown of what they are:

### 1. 📝 Prompts
- **What it is**: Your "Instruction Library."
- **Why use it**: This shows every version of the instructions we've given Tina. If you change her personality or the discount amount, you can see the history here.

### 2. 🤖 Models
- **What it is**: Tina's "Brain Version."
- **Why use it**: Think of this as the "Signature" of the current agent logic. It tells the system exactly which prompt and settings to use to get the best results.

### 3. ⚖️ Evaluation
- **What it is**: The "Report Card."
- **Why use it**: Instead of looking at one call, this looks at a whole group (like 100 calls) and gives an overall grade on how helpful or accurate Tina was.

### 4. 🕵️‍♀️ Traces
- **What it is**: The "Security Camera."
- **Why use it**: This is a minute-by-minute timeline of exactly what Tina did during a call. You can see her calculating the price, starting the call, and sending the text message.

---

## 🧭 How to Read the Dashboard

When you open the link, you will see a table. Here is what each part means:

### 1. The "Runs" (The Diary Entries)
Each row in the table is one "Batch" of calls. 
- **Example**: If you ran the script on Monday morning, you will see a run called "Batch_Run_2026-01-14".

### 2. Parameters (The "Inputs")
These are the settings you used for that run.
- **Example**: `dry_run = True` means it was just a test. `dry_run = False` means real calls were made.

### 3. Metrics (The "Scores")
This is the most important part! It shows the results:
- **avg_lead_score**: A score from 0 to 100. Higher is better! It means customers were more interested.
- **conversion_rate**: The % of people who said "Yes, send me the link!"
- **hot_leads_pct**: What percentage of customers are ready to buy *right now*.

### 4. Artifacts (The "Files")
If you click on a specific run, you can find a section called "Artifacts."
- We save the `output.csv` file there. This is your master record of every single call, transcript, and customer response for that specific day.

---

## 📝 New: "Prompt Management"
I have also added a system to track your **Instruction Letters (Prompts)**.

### What it does:
Every time you run the script, it saves the current version of your `vapi_system_prompt.txt` to MLflow.
- This means if you change the prompt on Tuesday, you can compare it to the prompt from Monday.
- You can find this in the **"Prompt Engineering"** or **"Models"** section of MLflow (depending on your layout).

### Why use it?
If your **Conversion Rate** drops, you can look back and see exactly what changed in your instructions to Tina. It makes it very easy to go back to an "older, better" version of your prompt.

---

## 🌓 How to Compare Two Days
One of the best things about MLflow is comparing results:
1.  **Select two or more runs** by clicking the checkboxes on the left side of the table.
2.  Click the **"Compare"** button at the top.
3.  You will see a side-by-side view. This makes it very easy to see which day was more successful!

---

## 🕵️‍♀️ New: "Traces" (Observability)
I have added a new "GenAI" feature called **Tracing**. This is like a security camera for Tina.

### What is a Trace?
When a call happens, Tina does several things:
1. She calculates the price.
2. She starts the call.
3. She sends a text message.

In MLflow, there is now a **"Traces" tab** at the top. 
- It shows you a **Timeline** of exactly what happened and when.
- You can click on "Make Call" or "Send SMS" in the timeline to see the exact data Tina used.

---

## 📈 Example: How to use this for Business
Let's say you want to try two different ways of talking to customers:

- **Week 1**: Tina is very polite and formal.
- **Week 2**: Tina is friendly, casual, and offers a 15% discount.

You can look at MLflow and compare:
- Did the **Conversion Rate** go up in Week 2?
- Did customers spend more time on the phone (**avg_call_duration**)?

MLflow tells you exactly which strategy is making more money!

---

## 🛠️ Summary of "What to Do"
1. **Run the calls** using `python src/main_mlflow.py`.
2. **Open the Dashboard** at `http://127.0.0.1:5005`.
3. **Compare your runs** to see which day or which list of customers had the best "Score."
4. **Download the Output** from the "Artifacts" section if you need to see exactly what one specific customer said.

---
**Enjoy tracking your growth! 🚀**
