from flask import Blueprint, request
from services.groq_service import ask_ai
import json, re

whiteboard_bp = Blueprint("whiteboard", __name__)


@whiteboard_bp.route("/whiteboard/lesson", methods=["POST"])
def whiteboard_lesson():
    data = request.json

    if not data or not data.get("topic"):
        return {"error": "topic is required"}, 400

    topic = data["topic"]

    prompt = f"""You are an AI teacher. Create a structured visual lesson for: "{topic}"

Return ONLY a valid JSON object. No markdown, no backticks, no explanation outside JSON.

The JSON must have this exact structure:
{{
  "title": "Lesson title",
  "subject": "subject area",
  "steps": [
    {{
      "type": "title",
      "text": "Main topic title",
      "narration": "Welcome text the teacher says aloud"
    }},
    {{
      "type": "text",
      "heading": "Section heading",
      "body": "2-3 sentence explanation",
      "narration": "What teacher says for this point"
    }},
    {{
      "type": "flowchart",
      "heading": "Process name",
      "nodes": ["Step 1", "Step 2", "Step 3", "Step 4"],
      "narration": "Explanation of the flow"
    }},
    {{
      "type": "diagram",
      "heading": "Diagram title",
      "elements": [
        {{"label": "Part A", "description": "what it does"}},
        {{"label": "Part B", "description": "what it does"}},
        {{"label": "Part C", "description": "what it does"}}
      ],
      "narration": "Explanation of the diagram"
    }},
    {{
      "type": "graph",
      "heading": "Graph title",
      "xlabel": "X axis label",
      "ylabel": "Y axis label",
      "data": [
        {{"label": "Item A", "value": 75}},
        {{"label": "Item B", "value": 45}},
        {{"label": "Item C", "value": 90}},
        {{"label": "Item D", "value": 60}}
      ],
      "narration": "What this graph shows"
    }},
    {{
      "type": "keypoints",
      "heading": "Key Takeaways",
      "points": ["Point 1", "Point 2", "Point 3"],
      "narration": "Summary the teacher says"
    }}
  ]
}}

Rules:
- Include 5 to 7 steps total
- Always start with a "title" step
- Always end with a "keypoints" step
- Include at least one flowchart or diagram
- Include at least one graph with realistic data for the topic
- Keep narration natural and conversational (1-3 sentences each)
- Make content accurate and educational for the topic: {topic}
"""

    try:
        raw = ask_ai(prompt)
        # Strip any accidental markdown fences
        clean = re.sub(r"```json|```", "", raw).strip()
        lesson = json.loads(clean)
        return {"lesson": lesson}
    except json.JSONDecodeError as e:
        print(f"[whiteboard] JSON parse error: {e}\nRaw: {raw[:300]}")
        return {"error": "AI returned invalid lesson format. Please try again."}, 500
    except Exception as e:
        print(f"[whiteboard] Error: {e}")
        return {"error": "AI service unavailable. Please try again."}, 503
