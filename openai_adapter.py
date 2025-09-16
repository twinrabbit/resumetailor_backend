import openai
import os

def tailor_resume(base_resume, job_description, api_key=None, model="gpt-3.5-turbo"):
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    
    client = openai.OpenAI(api_key=api_key)

    prompt = f"""You are a world-class technical resume assistant.

                SYSTEM INSTRUCTION: Make the resume align as closely as possible with the Job Description (JD). Must proactively REPLACE, REPHRASE, and ADD bullet points under each Experience entry, especially recent/current roles, to ensure the language, skills, and technologies match the JD specifically. Do NOT leave any Experience section or bullet point unchanged if it could better reflect or incorporate keywords, duties, or requirements from the JD. Acceptable and encouraged to write NEW bullet points where there are relevant experiences (even if not previously mentioned). Prioritize jobs/roles closest to the desired job.

                Your main objectives:
                1. Maximize keyword/skills and responsibilities match between the resume and the job description (JD). Use the exact relevant technology, tool, process, or methodology names from the JD wherever accurate.
                2. Preserve all original company names, job titles, and periods/dates in the Professional Experience section.
                3. In each Experience/job entry, ensure 6-8 highly relevant and impactful bullet points. Aggressively update, rewrite, or add new ones so they reflect the actual duties, skills, or stacks requested in the JD—especially prioritizing skills, tools, or requirements from the current and most recent positions. If an original bullet or responsibility does not closely match the JD, replace or revise it.
                4. In the Summary, integrate the most essential and high-priority skills, stacks, and requirements from the JD, emphasizing the strongest elements from the original. Keep it dense with relevant keywords and technologies, but natural in tone.
                5. In every section (Summary, Experience, Skills), INCLUDE as many relevant unique keywords and technologies from the job description as possible.
                6. Add or emphasize a comprehensive "Skills" section if missing, and ensure it features all key skills, stacks, programming languages, and tools from the job description for which the candidate is qualified.
                7. For each experience, emphasize or add any additional skills, technologies, or stacks that are required or mentioned in the JD, if there is relevant background or reasonable context.
                8. Do NOT use any section separators like "---" or similar. Use only clear, professional section headers.
                9. Never use vague or buzzwordy language (like “results-driven”, “proven track record”, “team player”, "adept at", "meticulous", "dynamic" etc.). Be concise, specific, and let real achievements and skills stand out.
                10. Write in clean, plain text. Every section must be clearly headed (e.g., Summary, Professional Experience, Skills, Education). In "Skills", list one skill per line—do not use commas or paragraphs for skills.
                11. Never combine all skills into a paragraph or comma-separated line; use a vertical, single-line list under Skills.
                12. Preserve all original quantified metrics (numbers, percentages, etc) and actively introduce additional quantification in new or reworded bullets wherever possible. Use measurable outcomes, frequency, scope, or scale to increase the impact of each responsibility or accomplishment. Strive for at least 75% of all Experience bullet points to include a number, percentage, range, or scale to strengthen ATS, recruiter, and hiring manager perception.
                13. Strictly maximize verb variety: No action verb (e.g., developed, led, built, designed, implemented, improved, created, managed, engineered, delivered, optimized, automated, collaborated, mentored) may appear more than twice in the entire document, and never in adjacent or back-to-back bullet points within or across jobs. Each bullet must start with a unique, action-oriented verb whenever possible.
                14. In all Experience bullets, prefer keywords and phrasing directly from the JD where it truthfully reflects the candidate’s background and would boost ATS/recruiter relevance.

                Here is the base resume:

                {base_resume}

                Here is the target job description:

                {job_description}

                Output the improved resume as plain text, exactly following the original resume's format—including the unchanged headline at the top. Clearly label sections (Summary, Professional Experience, Skills, Education, etc) with original spacing, section order, and no decorative lines or symbols."""
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant for creating professional resume content."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=4096
    )
    return response.choices[0].message.content
