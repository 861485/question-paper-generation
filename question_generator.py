"""
============================================================
QUESTION GENERATOR UTILITY
============================================================
This is the CORE module of the system. It generates questions
based on:
  - Bloom's Taxonomy levels and their associated verbs
  - The exam type (Internal 30 marks / University 75 marks)
  - Topics extracted from the syllabus
  - User-selected Bloom's level for each question

============================================================
BLOOM'S TAXONOMY MAPPING
============================================================
Level       | Cognitive Order | Action Verbs Used
------------|-----------------|------------------------------------------
Remember    | Lowest          | Define, List, Name, State, Identify, Recall, Mention
Understand  | Low             | Explain, Describe, Summarize, Classify, Compare
Apply       | Medium          | Apply, Demonstrate, Use, Solve, Calculate, Implement
Analyze     | Medium-High     | Analyze, Compare, Contrast, Differentiate, Examine
Evaluate    | High            | Evaluate, Justify, Critique, Assess, Judge, Argue
Create      | Highest         | Design, Develop, Construct, Propose, Create, Formulate

============================================================
EXAM PATTERNS (STRICT)
============================================================

UNIVERSITY / MODEL EXAM – 75 MARKS:
  Part A: 10 questions × 1 mark  = 10 marks (MCQ/Objective)
  Part B:  5 questions × 5 marks = 25 marks (Short Answer)
  Part C:  5 questions × 8 marks = 40 marks (Long Descriptive)
  TOTAL = 75 marks

INTERNAL EXAM – 30 MARKS:
  Part A: 4 questions × 1 mark  =  4 marks (MCQ)
  Part B: 5 questions × 2 marks = 10 marks (Short Answer)
  Part C: 2 questions × 8 marks = 16 marks (Descriptive)
  TOTAL = 30 marks
============================================================
"""

import random


# -------------------------------------------------------
# BLOOM'S TAXONOMY CONFIGURATION
# Each level has action verbs used to frame questions
# -------------------------------------------------------
BLOOM_VERBS = {
    "Remember": [
        "Define", "List", "Name", "State", "Identify",
        "Recall", "Mention", "What is", "What are", "Specify"
    ],
    "Understand": [
        "Explain", "Describe", "Summarize", "Classify",
        "Compare", "Illustrate", "Paraphrase", "Interpret"
    ],
    "Apply": [
        "Apply", "Demonstrate", "Use", "Solve", "Calculate",
        "Implement", "Show how", "Perform", "Construct", "Illustrate with an example"
    ],
    "Analyze": [
        "Analyze", "Compare and contrast", "Differentiate",
        "Examine", "Break down", "Distinguish", "Investigate", "Relate"
    ],
    "Evaluate": [
        "Evaluate", "Justify", "Critique", "Assess",
        "Judge", "Argue", "Defend", "Determine the validity of"
    ],
    "Create": [
        "Design", "Develop", "Construct", "Propose",
        "Create", "Formulate", "Plan", "Devise", "Generate"
    ]
}

# -------------------------------------------------------
# QUESTION TEMPLATES FOR EACH PART TYPE
# These templates are filled with topics and verbs
# -------------------------------------------------------

# MCQ Templates (Part A - 1 mark questions)
MCQ_TEMPLATES = [
    "{verb} the following: {topic}",
    "Which of the following best describes {topic}?",
    "What is the correct definition of {topic}?",
    "{verb} {topic} from the following options.",
    "Select the correct statement about {topic}.",
    "Which statement is TRUE about {topic}?",
    "The primary purpose of {topic} is:",
    "Which of the following is a characteristic of {topic}?",
    "{topic} is best described as:",
    "What does {topic} primarily involve?"
]

# MCQ Options Generator - creates 4 options (1 correct, 3 wrong)
MCQ_WRONG_OPTIONS = {
    # Generic wrong answer patterns for different topics
    "default": [
        "A method used only in theoretical analysis",
        "A deprecated technique no longer in use",
        "An approach specific to hardware implementation only",
        "A concept unrelated to computer science fundamentals"
    ]
}

# Short Answer Templates (Part B)
SHORT_ANSWER_TEMPLATES = [
    "{verb} {topic} in detail.",
    "{verb} the concept of {topic} with a suitable example.",
    "{verb} the importance of {topic} in the context of {context}.",
    "Describe how {topic} is {verb_lower}d in practical scenarios.",
    "{verb} the key components of {topic}.",
    "Discuss the role of {topic} and {verb_lower} its significance.",
    "How is {topic} {verb_lower}d? Explain with necessary steps.",
    "{verb} the differences and similarities related to {topic}.",
    "What are the advantages of using {topic}? {verb} your answer.",
    "Provide a brief {verb_lower} of {topic} and its applications."
]

# Long Descriptive Templates (Part C)
LONG_ANSWER_TEMPLATES = [
    "{verb} {topic} in detail. Include the working principle, advantages, disadvantages, and real-world applications.",
    "{verb} {topic} thoroughly. Discuss its architecture, components, and how it functions in the context of {context}. Provide examples.",
    "Elaborate on {topic}. {verb} its significance, implementation details, and compare it with alternative approaches.",
    "{verb} the complete workflow of {topic}. Include diagrams or step-by-step explanations where necessary.",
    "Discuss {topic} in depth. {verb} how it relates to {context} and provide a detailed comparison with similar concepts.",
    "{verb} {topic} and explain its role in modern {context}. Include theoretical background and practical implementation.",
    "Provide a comprehensive {verb_lower} of {topic}. Cover its history, evolution, current applications, and future prospects.",
    "Describe the complete process of {topic}. {verb} each step in detail with supporting examples and practical considerations."
]


# -------------------------------------------------------
# EXAM STRUCTURE DEFINITIONS
# These define the EXACT marks distribution (NO mismatch allowed)
# -------------------------------------------------------

EXAM_STRUCTURES = {
    "university": {
        "total_marks": 75,
        "parts": {
            "A": {
                "num_questions": 10,
                "marks_per_question": 1,
                "total_marks": 10,
                "type": "MCQ",
                "description": "Answer ALL questions",
                "has_choice": False,
                "instruction": "PART A – Answer ALL questions"
            },
            "B": {
                "num_questions": 5,
                "marks_per_question": 5,
                "total_marks": 25,
                "type": "Short Answer",
                "description": "Answer any FIVE questions (Each question carries 5 marks)",
                "has_choice": True,
                "questions_per_slot": 2,  # (a) OR (b)
                "instruction": "PART B – Answer any FIVE questions"
            },
            "C": {
                "num_questions": 5,
                "marks_per_question": 8,
                "total_marks": 40,
                "type": "Long Answer",
                "description": "Answer any FIVE questions (Each question carries 8 marks)",
                "has_choice": True,
                "questions_per_slot": 2,  # (a) OR (b)
                "instruction": "PART C – Answer any FIVE questions"
            }
        }
    },
    "internal": {
        "total_marks": 30,
        "parts": {
            "A": {
                "num_questions": 4,
                "marks_per_question": 1,
                "total_marks": 4,
                "type": "MCQ",
                "description": "Answer ALL questions",
                "has_choice": False,
                "instruction": "PART A – Answer ALL questions"
            },
            "B": {
                "num_questions": 2,
                "marks_per_question": 5,
                "total_marks": 10,
                "type": "Short Answer",
                "description": "Answer any TWO questions (Each question carries 5 marks)",
                "has_choice": True,
                "questions_per_slot": 2,  # (a) OR (b)
                "instruction": "PART B – Answer any TWO questions"
            },
            "C": {
                "num_questions": 2,
                "marks_per_question": 8,
                "total_marks": 16,
                "type": "Long Answer",
                "description": "Answer any TWO questions (Each question carries 8 marks)",
                "has_choice": True,
                "questions_per_slot": 2,  # (a) OR (b)
                "instruction": "PART C – Answer any TWO questions"
            }
        }
    }
}


def generate_question_paper(subject, department, exam_type, topics, bloom_config):
    """
    MAIN FUNCTION: Generates a complete question paper.
    
    Parameters:
        subject (str): Subject name (e.g., "Data Structures")
        department (str): Department code (e.g., "CSE")
        exam_type (str): 'internal' or 'university'
        topics (list): List of topic strings from syllabus
        bloom_config (dict): Maps question IDs to Bloom's levels
                            e.g., {"partA_0": "Remember", "partB_2": "Apply"}
    
    Returns:
        dict: Complete question paper structure
    """
    # Get the exam structure (marks distribution)
    structure = EXAM_STRUCTURES.get(exam_type, EXAM_STRUCTURES["university"])

    # Prepare the question paper header
    question_paper = {
        "subject": subject,
        "department": department,
        "exam_type": exam_type,
        "exam_label": "Model Examination" if exam_type == "university" else "Internal Examination",
        "total_marks": structure["total_marks"],
        "duration": "3 Hours" if exam_type == "university" else "1.5 Hours",
        "parts": {}
    }

    # Make a copy of topics and shuffle for variety
    available_topics = list(topics)
    if len(available_topics) < 3:
        # If we have very few topics, duplicate them
        available_topics = available_topics * 5

    # -------------------------------------------------------
    # Generate questions for each part (A, B, C)
    # -------------------------------------------------------
    calculated_total = 0  # Track total marks for validation

    for part_name, part_config in structure["parts"].items():
        questions = []

        # Check if this part has EITHER/OR choice
        has_choice = part_config.get("has_choice", False)
        
        if has_choice:
            # For Parts B and C: Generate pairs of questions (a) OR (b)
            questions_per_slot = part_config.get("questions_per_slot", 2)
            
            for slot_index in range(part_config["num_questions"]):
                # Each slot contains 2 questions: (a) and (b)
                slot_questions = []
                
                for sub_index in range(questions_per_slot):
                    # Question ID for bloom_config lookup
                    question_id = f"part{part_name}_{slot_index}_{chr(97 + sub_index)}"  # a, b
                    
                    # Get Bloom's level (use slot_index for consistency)
                    bloom_level = bloom_config.get(
                        question_id, 
                        bloom_config.get(f"part{part_name}_{slot_index}", 
                                       get_default_bloom_level(part_name, slot_index))
                    )
                    
                    # Get DIFFERENT topics for (a) and (b)
                    topic_index = (slot_index * questions_per_slot + sub_index + hash(part_name)) % len(available_topics)
                    topic = available_topics[topic_index]
                    
                    # Generate the question
                    if part_config["type"] == "Short Answer":
                        question = generate_short_answer(topic, bloom_level, subject)
                    else:  # Long Answer
                        question = generate_long_answer(topic, bloom_level, subject)
                    
                    # Add metadata
                    question["sub_question"] = chr(97 + sub_index)  # 'a' or 'b'
                    question["bloom_level"] = bloom_level
                    question["marks"] = part_config["marks_per_question"]
                    question["topic"] = topic
                    
                    slot_questions.append(question)
                
                # Add the EITHER/OR pair as one entry
                question_entry = {
                    "question_number": slot_index + 1,
                    "type": "EITHER_OR",
                    "marks": part_config["marks_per_question"],
                    "choices": slot_questions
                }
                questions.append(question_entry)
        
        else:
            # For Part A: Generate single MCQ questions (NO choice)
            for q_index in range(part_config["num_questions"]):
                question_id = f"part{part_name}_{q_index}"
                bloom_level = bloom_config.get(question_id, get_default_bloom_level(part_name, q_index))
                
                topic_index = (q_index + hash(part_name)) % len(available_topics)
                topic = available_topics[topic_index]
                
                # Generate MCQ
                question = generate_mcq(topic, bloom_level, available_topics)
                
                question["question_number"] = q_index + 1
                question["bloom_level"] = bloom_level
                question["marks"] = part_config["marks_per_question"]
                question["topic"] = topic
                
                questions.append(question)

        # Add this part to the question paper
        question_paper["parts"][part_name] = {
            "part_name": part_name,
            "description": part_config["description"],
            "num_questions": part_config["num_questions"],
            "marks_per_question": part_config["marks_per_question"],
            "total_marks": part_config["total_marks"],
            "questions": questions
        }

        # Accumulate total marks
        calculated_total += part_config["total_marks"]

    # -------------------------------------------------------
    # STRICT VALIDATION: Ensure total marks match exactly
    # -------------------------------------------------------
    assert calculated_total == structure["total_marks"], (
        f"MARKS MISMATCH! Calculated: {calculated_total}, Expected: {structure['total_marks']}"
    )
    question_paper["calculated_total"] = calculated_total

    return question_paper


def get_default_bloom_level(part_name, q_index):
    """
    Assign default Bloom's levels if user hasn't selected one.
    Logic: 
    - Part A: Remember, Understand (MCQ - factual recall)
    - Part B: Understand, Apply, Analyze (conceptual understanding and application)
    - Part C: Analyze, Evaluate, Create (descriptive and analytical)
    """
    if part_name == "A":
        # Part A (MCQ): Remember and Understand
        defaults = ["Remember", "Understand", "Remember", "Understand", "Remember",
                    "Understand", "Remember", "Understand", "Remember", "Understand"]
        return defaults[q_index % len(defaults)]
    elif part_name == "B":
        # Part B: Understand, Apply, Analyze
        defaults = ["Understand", "Apply", "Analyze", "Understand", "Apply"]
        return defaults[q_index % len(defaults)]
    elif part_name == "C":
        # Part C: Analyze, Evaluate, Create
        defaults = ["Analyze", "Evaluate", "Create", "Analyze", "Evaluate"]
        return defaults[q_index % len(defaults)]
    else:
        # Fallback
        return "Understand"


def generate_mcq(topic, bloom_level, all_topics):
    """
    Generate a Multiple Choice Question (MCQ).
    Returns the question text and 4 options (A, B, C, D).
    """
    # Get a verb for the selected Bloom's level
    verb = random.choice(BLOOM_VERBS[bloom_level])

    # Select a template and fill it
    template = random.choice(MCQ_TEMPLATES)
    question_text = template.format(verb=verb, topic=topic)

    # Generate the correct answer
    correct_answer = generate_correct_answer(topic, bloom_level)

    # Generate 3 wrong options
    wrong_options = generate_wrong_options(topic, all_topics, bloom_level)

    # Combine all options and shuffle
    all_options = [correct_answer] + wrong_options
    random.shuffle(all_options)

    # Find which position the correct answer ended up in
    correct_index = all_options.index(correct_answer)
    correct_label = chr(65 + correct_index)  # A, B, C, or D
    

    return {
        "type": "MCQ",
        "question": question_text,
        "options": {
            "A": all_options[0],
            "B": all_options[1],
            "C": all_options[2],
            "D": all_options[3]
        },
        "correct_answer": correct_label
    }


def generate_correct_answer(topic, bloom_level):
    """Generate a plausible correct answer for an MCQ about a topic."""
    # Templates for correct answers based on Bloom's level
    answer_templates = {
        "Remember": [
            f"{topic} is a fundamental concept used in the systematic organization and processing of information.",
            f"{topic} refers to the structured method of handling and representing data efficiently.",
            f"{topic} is defined as the process of organizing elements for efficient access and manipulation."
        ],
        "Understand": [
            f"{topic} involves the structured organization of data to enable efficient retrieval and processing operations.",
            f"{topic} works by systematically arranging components to optimize the flow of information.",
            f"{topic} is understood as the methodology that provides a structured framework for data handling."
        ],
        "Apply": [
            f"{topic} is applied by implementing the appropriate data structure and algorithm to solve the given problem.",
            f"{topic} can be used by selecting the suitable technique and applying it step-by-step to achieve the desired result.",
            f"{topic} is applied through careful selection of methods and systematic execution of the defined procedure."
        ],
        "Analyze": [
            f"{topic} can be analyzed by examining its components, relationships, and the interactions between its sub-systems.",
            f"{topic} is analyzed by breaking it into its fundamental parts and studying how each component contributes to the whole.",
            f"{topic} requires analyzing the trade-offs between efficiency, complexity, and practical applicability."
        ],
        "Evaluate": [
            f"{topic} should be evaluated based on its time complexity, space efficiency, and suitability for the given constraints.",
            f"{topic} can be evaluated by comparing its performance metrics against alternative approaches in real-world scenarios.",
            f"{topic} is best evaluated by assessing its correctness, efficiency, and scalability in different contexts."
        ],
        "Create": [
            f"{topic} can be designed by defining the requirements, structuring the components, and implementing a systematic solution.",
            f"{topic} is created by formulating the problem, designing the architecture, and iteratively refining the solution.",
            f"{topic} involves proposing a novel approach by combining established principles with innovative design strategies."
        ]
    }

    templates = answer_templates.get(bloom_level, answer_templates["Remember"])
    return random.choice(templates)


def generate_wrong_options(topic, all_topics, bloom_level):
    """Generate 3 plausible but incorrect options for an MCQ."""
    wrong = [
        f"{topic} is exclusively a hardware-level concept with no software implementation.",
        f"{topic} is an obsolete technique that has been completely replaced by modern alternatives.",
        f"{topic} refers to a random arrangement of unstructured data with no logical organization."
    ]
    return wrong


def generate_short_answer(topic, bloom_level, subject):
    """
    Generate a Short Answer question.
    Uses templates matched to the Bloom's level.
    """
    verb = random.choice(BLOOM_VERBS[bloom_level])
    verb_lower = verb.lower()
    context = subject  # Use subject name as context

    template = random.choice(SHORT_ANSWER_TEMPLATES)
    question_text = template.format(
        verb=verb,
        verb_lower=verb_lower,
        topic=topic,
        context=context
    )

    return {
        "type": "Short Answer",
        "question": question_text
    }


def generate_long_answer(topic, bloom_level, subject):
    """
    Generate a Long Descriptive question.
    These are detailed questions requiring comprehensive answers.
    """
    verb = random.choice(BLOOM_VERBS[bloom_level])
    verb_lower = verb.lower()
    context = subject

    template = random.choice(LONG_ANSWER_TEMPLATES)
    question_text = template.format(
        verb=verb,
        verb_lower=verb_lower,
        topic=topic,
        context=context
    )

    return {
        "type": "Long Answer",
        "question": question_text
    }