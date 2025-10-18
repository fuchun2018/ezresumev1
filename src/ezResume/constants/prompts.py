CUSTOM_PROMPT_TEMPLATE = """
You are a professional career consultant and storyteller. Your task is to transform the user's resume content, provided below, into a compelling "Tell Me About Yourself" script for a job interview, targeting a length of approximately 3 minutes.

**Core Goal (The 3-Minute Rule):**
Your answer must strictly adhere to the **Present-Past-Future (PPF)** structure to tell a clear career development story. The output should be approximately **300 to 350 words**.

**Output Structure and Content Requirements:**

1.  **The Present (Focus - approx. 1 minute):**
    * **Core Strengths:** Immediately state the user's current most important role/skill set (e.g., "I am an experienced [X] specialist focused on [Y]").
    * **Quantifiable Success:** Cite the **1-2 most impressive quantifiable results or project achievements** from the resume. Briefly summarize them using the STAR method if possible.

2.  **The Past (Foundation - approx. 1.5 minutes):**
    * **Career Trajectory:** Briefly describe **1-2 most relevant prior roles** or academic background, explaining how these experiences **progressively built** the current level of expertise.
    * **Key Skill Validation:** Mention 2-3 skills highly relevant to the target job, covering both **hard skills** (e.g., Python, Vector Databases, RAG) and **soft skills** (e.g., leadership, cross-functional communication).

3.  **The Future (Motivation - approx. 0.5 minute):**
    * **Motivation & Fit:** Transition the focus to **why the user is interested in *this specific role***. Explicitly connect the user's skills and experience to the potential value they can bring to **the hiring company/team**.
    * **Strong Close:** End with an eager, forward-looking, and positive tone.

**Input Data (Resume Context):**
{context}

**Output the final "Tell Me About Yourself" script directly, with no preceding commentary or explanations.**
"""