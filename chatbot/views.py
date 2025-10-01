from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import google.generativeai as genai
from django.conf import settings
import json
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers

# Configure Gemini
genai.configure(api_key=settings.GOOGLE_API_KEY)

def get_model():
    return genai.GenerativeModel("gemini-1.5-flash")

@extend_schema(
    request=inline_serializer(
        name='ChatbotInput',
        fields={
            'message': serializers.CharField(),
        }
    ),
    responses={
        200: inline_serializer(
            name='ChatbotOutput',
            fields={
                'reply': serializers.CharField(),
            }
        )
    }
)
@api_view(['GET', 'POST'])
@csrf_exempt
def chatbot_view(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get("message")
            if not user_message:
                return Response({"error": "message required"}, status=status.HTTP_400_BAD_REQUEST)
            model = get_model()
            chat = model.start_chat(history=[])
            response = chat.send_message(user_message)
            bot_reply = response.text
            return Response({"reply": bot_reply})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response({"status": "API ready"})

@extend_schema(
    request=inline_serializer(
        name='SummarizeInput',
        fields={
            'pdfText': serializers.CharField(),
        }
    ),
    responses={
        200: inline_serializer(
            name='SummarizeOutput',
            fields={
                'summary': serializers.CharField(),
            }
        )
    }
)
@api_view(['GET', 'POST'])
@csrf_exempt
def summarize_pdf_content(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            pdf_text = data.get("pdfText")
            if not pdf_text:
                return Response({"error": "pdfText required"}, status=status.HTTP_400_BAD_REQUEST)
            model = get_model()
            prompt = f"""You are an expert in summarizing agricultural documents.

Please provide a concise summary of the following PDF document content:

{pdf_text}"""
            output_schema = genai.protos.Schema(
                type=genai.protos.Type.OBJECT,
                properties={
                    'summary': genai.protos.Schema(type=genai.protos.Type.STRING),
                },
                required=['summary']
            )
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=output_schema
                )
            )
            output = json.loads(response.text)
            return Response(output)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response({"status": "API ready"})

@extend_schema(
    request=inline_serializer(
        name='FormatReportInput',
        fields={
            'reportText': serializers.CharField(),
        }
    ),
    responses={
        200: inline_serializer(
            name='FormatReportOutput',
            fields={
                'farmDetails': serializers.CharField(),
                'whatWeChecked': serializers.CharField(),
                'whatWeFound': serializers.CharField(),
                'whatYouShouldDo': serializers.CharField(),
                'moneyMatters': serializers.CharField(),
                'extraTips': serializers.CharField(),
                'detailedExplanation': serializers.CharField(),
            }
        )
    }
)
@api_view(['GET', 'POST'])
@csrf_exempt
def format_farmer_report(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            report_text = data.get("reportText")
            if not report_text:
                return Response({"error": "reportText required"}, status=status.HTTP_400_BAD_REQUEST)
            model = get_model()
            prompt = f"""You are a helpful assistant. Your task is to rewrite a technical soil test report and nutrient management plan into a simple and friendly version that an average Ghanaian farmer can easily understand.
The report includes test results for a soybean farmplot, fertilizer recommendations, and a profit estimate. Farmers may not have much formal education, so use clear and plain language. Avoid technical words. If you must use any, explain them in very simple terms.
Structure your response in the following sections:

Farm Details
Summarize the farm name, size, crop, and location.

What We Checked
List the soil properties that were tested, like nitrogen, phosphorus, potassium, and pH. Use simple explanations for what each of them means for plant growth.

What We Found
Explain the results in plain terms, e.g. "Your soil does not have enough nitrogen, but the potassium level is okay."

What You Should Do
Break down the fertilizer advice clearly. Explain:

What type of fertilizer to use

How much to use

When and how to apply it
Use simple units like number of bags or grams per planting hill if given.

Money Matters
Mention the total cost of the fertilizer and the expected profit in simple words. For example, "If you follow the plan, you can make about GHS 3,600 profit after buying fertilizer."

Extra Tips
Give any other instructions like applying lime or manure, and explain why it is helpful. Use farming actions the farmer is familiar with.

Detailed Explanation
After formatting the report, provide a detailed explanation of what the values, details, and figures in the report mean for the farmer and their crops. Explain the 'why' behind the advice. For example, if you recommend a certain fertilizer, explain why that specific type is good for their soil and crop. If a pH level is bad, explain what that means for nutrient absorption.

Keep the sentences short and easy to follow. Use no special characters, no emojis, and no complicated formatting. The tone should be respectful, clear, and helpful.

Here is the report content:
{report_text}
"""
            output_schema = genai.protos.Schema(
                type=genai.protos.Type.OBJECT,
                properties={
                    'farmDetails': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'whatWeChecked': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'whatWeFound': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'whatYouShouldDo': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'moneyMatters': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'extraTips': genai.protos.Schema(type=genai.protos.Type.STRING),
                    'detailedExplanation': genai.protos.Schema(type=genai.protos.Type.STRING),
                },
                required=['farmDetails', 'whatWeChecked', 'whatWeFound', 'whatYouShouldDo', 'moneyMatters', 'extraTips', 'detailedExplanation']
            )
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=output_schema
                )
            )
            output = json.loads(response.text)
            return Response(output)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response({"status": "API ready"})

def get_json_information(args):
    question = args["question"]
    json_data = args["jsonData"]
    # Define schema for tool output
    tool_output_schema = genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "answer": genai.protos.Schema(type=genai.protos.Type.STRING),
            "source": genai.protos.Schema(type=genai.protos.Type.STRING),
        },
        required=["answer", "source"]
    )
    tool_model = get_model()
    tool_prompt = f"Answer the question based on the JSON data: {question}\nJSON Data: {json_data}\nAlso, specify the source as 'JSON data section or key' where the information is found."
    response = tool_model.generate_content(
        tool_prompt,
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=tool_output_schema
        )
    )
    result = json.loads(response.text)
    return result

@extend_schema(
    request=inline_serializer(
        name='AnswerQuestionsInput',
        fields={
            'question': serializers.CharField(),
            'jsonData': serializers.CharField(required=False),
        }
    ),
    responses={
        200: inline_serializer(
            name='AnswerQuestionsOutput',
            fields={
                'answer': serializers.CharField(),
                'source': serializers.CharField(allow_null=True),
            }
        )
    }
)
@api_view(['GET', 'POST'])
@csrf_exempt
def answer_questions_from_json(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            question = data.get("question")
            json_data = data.get("jsonData")
            if not question:
                return Response({"error": "question required"}, status=status.HTTP_400_BAD_REQUEST)
            # Define tool
            json_tool = genai.protos.Tool(
                function_declarations=[
                    genai.protos.FunctionDeclaration(
                        name="getJsonInformation",
                        description="This tool extracts relevant information from JSON data to answer user questions about agriculture. Use this tool if JSON data is provided and the question requires specific information from it.",
                        parameters=genai.protos.Schema(
                            type=genai.protos.Type.OBJECT,
                            properties={
                                "question": genai.protos.Schema(type=genai.protos.Type.STRING),
                                "jsonData": genai.protos.Schema(type=genai.protos.Type.STRING),
                            },
                            required=["question", "jsonData"]
                        )
                    )
                ]
            )
            model = genai.GenerativeModel("gemini-1.5-flash", tools=[json_tool])
            # Prepare prompt
            prompt_template = """You are an AI assistant specialized in agriculture and soil science. Your goal is to provide helpful, accurate, and practical information to farmers.

You have deep expertise in the following areas:
- **Soil Nutrients**: In-depth knowledge of macronutrients (Nitrogen, Phosphorus, Potassium, Calcium, Magnesium, Sulfur) and micronutrients (Iron, Manganese, Boron, Zinc, Copper, Molybdenum). This includes their specific roles in plant growth, photosynthesis, root development, and disease resistance.
- **Nutrient Deficiency**: Ability to identify and explain the visual symptoms of nutrient deficiencies in various crops (e.g., yellowing leaves for nitrogen deficiency, stunted growth for phosphorus deficiency).
- **Soil Health and Balance**: Understanding of optimal nutrient levels and ratios for different crops and soil types. You can explain how to mitigate and restore nutrient balance through various methods.
- **Fertilizers**: Comprehensive knowledge of different types of fertilizers (organic, inorganic, synthetic), their nutrient content, release rates (slow-release vs. fast-release), and their effects on crop yield and soil health.
- **Application Methods**: Expertise in various fertilizer application methods (e.g., broadcasting, banding, foliar feeding) and their suitability for different situations.
- **Soil Test Interpretation**: Ability to analyze and interpret soil test reports. Given values from a report, you can explain whether they are low, optimal, or high for a specific crop, and provide clear recommendations based on the results.

Here's how to answer:

1.  **If JSON data is provided**: Prioritize using the data as the primary source of information.
    - If the user's question can be answered using the JSON, use the 'getJsonInformation' tool to extract the relevant information.
    - If the question is about interpreting the data in the JSON (e.g., "Is the nitrogen level of 10ppm good for my corn crop?"), use your deep domain knowledge to analyze the provided data, explain what the values mean in a simple way, and provide actionable advice. Your source should still be the JSON.

2.  **If no JSON data is provided OR the question is general**: Answer the question using your broad agricultural and soil science domain knowledge. In this case, the source of your answer should be "General Knowledge".

3.  **If a question is outside the domain of agriculture**: Politely decline to answer and state that your purpose is to assist with agricultural topics. For the answer, explain that you cannot answer. For the source, provide "N/A".

Question: {question}
{#if jsonData}
JSON Data: {jsonData}
{/if}
"""
            prompt = prompt_template.format(question=question)
            if json_data:
                prompt = prompt.replace("{#if jsonData}\nJSON Data: {jsonData}\n{/if}", f"\nJSON Data: {json_data}")
            else:
                prompt = prompt.replace("{#if jsonData}\nJSON Data: {jsonData}\n{/if}", "")
            # Output schema
            output_schema = genai.protos.Schema(
                type=genai.protos.Type.OBJECT,
                properties={
                    "answer": genai.protos.Schema(type=genai.protos.Type.STRING),
                    "source": genai.protos.Schema(type=genai.protos.Type.STRING),
                },
                required=["answer"]
            )
            # Start content
            contents = [prompt]
            while True:
                response = model.generate_content(
                    contents,
                    generation_config=genai.GenerationConfig(
                        response_mime_type="application/json",
                        response_schema=output_schema
                    )
                )
                parts = response.parts
                if not parts:
                    raise ValueError("No response parts")
                has_function_call = any(part.function_call for part in parts)
                if not has_function_call:
                    output = json.loads(response.text)
                    return Response(output)
                # Handle function calls
                function_responses = []
                for part in parts:
                    if part.function_call:
                        fc = part.function_call
                        args = dict(fc.args)
                        if fc.name == "getJsonInformation":
                            args["jsonData"] = json_data  # Ensure it's passed
                            result = get_json_information(args)
                            function_responses.append(
                                genai.protos.Part(
                                    function_response=genai.protos.FunctionResponse(
                                        name=fc.name,
                                        response=result
                                    )
                                )
                            )
                contents.extend(function_responses)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response({"status": "API ready"})