from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from schema import Schema, And, Use, Optional, SchemaError
from dotenv import load_dotenv
import openai
import os
import numpy as np
import json
import requests
from starlette.background import BackgroundTask
from starlette.responses import JSONResponse
load_dotenv()

openai.api_key = os.getenv('OPEN_AI_KEY')
# elevenlabs_key = os.getenv('ELEVENLABS_KEY')

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_QUESTIONS = 10

# Set up google cloud service
from google.cloud import texttospeech
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = './clean-pilot-403004-b6f621d05418.json'
# Instantiates a client
t2s_client = texttospeech.TextToSpeechClient()


@app.get("/")
async def root():
    return {"message": "Hello World"}


# Candidate side
@app.post("/start_interview")
async def startInterview(user_id: str = Form(...), jd_id: str = Form(...)):
    print("Received user_id:", user_id)
    print("Received jd_id:", jd_id)
    user_name = getNameFromID(user_id)
    first_message = f'Hello, {user_name} and welcome to AI interview. My name is John, a virtual agent. I\'m here to conduct a fair and insightful interview, designed to help us understand your skills, experiences, and qualifications better. Relax, take a deep breath, and feel free to respond as you would in a typical interview. I\'m here to listen and learn from you. Are you ready to begin?'
    saveMessages('', first_message, user_id, jd_id)
    audio_output = text2Speech(first_message)

    def iterfile():
        yield audio_output

    return StreamingResponse(iterfile(), media_type="audio/mpeg")


@app.post("/stop_interview")
async def stopInterview(user_id: str = Form(...), jd_id: str = Form(...)):

    task = BackgroundTask(generateReport, user_id, jd_id)

    message = {'status': 'Evaluation report generated successfully'}
    return JSONResponse(message, background=task)



@app.post("/post_audio")
async def postAudio(file: UploadFile, user_id: str = Form(...), jd_id: str = Form(...)):
    print("Received user_id:", user_id)
    print("Received jd_id:", jd_id)
    print("Received file size:", file.size)

    user_message = transcribeAudio(file)
    status = checkInterviewStatus(user_id, jd_id)
    if status:
        chat_response = getChatResponse(user_message, user_id, jd_id)
    else:
        user_name = getNameFromID(user_id)
        chat_response = f'Oh, I think our meeting is long enough. Thank you, {user_name}, for sharing your valuable insights and experiences with us today. We\'ll now conclude this interview, and our team will carefully review your responses. If you have any additional information to share or questions about the next steps, please don\'t hesitate to reach out. Your time and effort are greatly appreciated, and we look forward to the possibility of having you join our team. Have a wonderful day!'
        saveMessages('', chat_response, user_id, jd_id)

    audio_output = text2Speech(chat_response)

    def iterfile():
        yield audio_output

    return StreamingResponse(iterfile(), media_type="audio/mpeg")


@app.post("/get_interview_status")
async def getInterviewStatus(user_id: str = Form(...), jd_id: str = Form(...)):
    status = checkInterviewStatus(user_id, jd_id, MAX_QUESTIONS + 1)
    return status


# @app.get("/clear")
# async def clearHistory():
#     file = 'database.json'
#     open(file, 'w')
#     return {"message": "Chat history has been cleared"}


# Interviewer side
@app.post("/upload_jd")
async def postJD(file: UploadFile):
    print("Received file size:", file.size)
    with open('temp/' + file.filename, 'wb') as buffer:
        buffer.write(file.file.read())
    jd_file = open('temp/' + file.filename, 'r')
    jd_id = file.filename.split('.')[0]
    data = jd_file.read()
    # Check the database
    folder_path = 'database/' + jd_id
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)
    file_path = folder_path + '/JD.txt'
    with open(file_path, 'w') as f:
        f.write(data)

    # Extract JD information
    task = BackgroundTask(background_extractJd, folder_path, data)

    message = {'status': 'Upload JD successful'}
    return JSONResponse(message, background=task)


@app.post("/upload_jd_form")
async def postJDForm(jd_id: str=Form(...) , position: str =Form(...), requirements: str=Form(...)):
    data = f'Position: {position}\n\nRequirements:\n{requirements}'
    # Check the database
    folder_path = 'database/' + jd_id
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)
    file_path = folder_path + '/JD.txt'
    with open(file_path, 'w') as f:
        f.write(data)

    # Extract JD information
    task = BackgroundTask(background_extractJd, folder_path, data)

    message = {'status': 'Upload JD successful'}
    return JSONResponse(message, background=task)


@app.post("/request_jd")
async def requestJD():
    jd_list = os.listdir('./database')
    return jd_list


@app.post("/request_candidate")
async def requestCandidate(jd_id: str = Form(...)):
    # Check if the database exist
    exist = checkDatabase(jd_id=jd_id)
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')

    folder_path = 'database/' + jd_id
    candidate_list = []
    for item in os.listdir(folder_path):
        item_path = folder_path + '/' + item
        if os.path.isdir(item_path):
            score, evaluation = getEvaluationScore(user_id=item, jd_id=jd_id)
            candidate_list.append({'name': item, 'score': score, 'evaluation': evaluation})
    return candidate_list


@app.post("/request_interview_history")
async def requestInterviewHistory(jd_id: str = Form(...), user_id: str = Form(...)):
    # Check if the interview history file exist
    exist = checkDatabase(user_id=user_id, jd_id=jd_id, file='message')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')

    report_path = 'database/' + jd_id + '/' + user_id + '/interview_history.json'
    file = open(report_path)
    report = json.load(file)
    return report


@app.post("/request_report")
async def requestReport(jd_id: str = Form(...), user_id: str = Form(...)):
    # Check if the report file exist
    exist = checkDatabase(user_id=user_id, jd_id=jd_id, file='report')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')

    report_path = 'database/' + jd_id + '/' + user_id + '/report.json'
    file = open(report_path)
    report = json.load(file)
    return report


# Functions
def transcribeAudio(file):
    """Transcribe user's audio to text using OpenAI transcribe API

    Args:
        file: Audio file (mp3)

    Returns:
        string: The transcribed user message
    """
    with open('temp/' + file.filename, 'wb') as buffer:
        buffer.write(file.file.read())
    audio_file = open('temp/' + file.filename, "rb")
    transcript = openai.Audio.transcribe("whisper-1", audio_file)
    # print(transcript)
    return transcript['text']


def background_extractJd(folder_path, data):

    extracted_jd = extractJd(data)
    file_path = folder_path + '/extracted_JD.json'
    with open(file_path, 'w') as f:
        json.dump(extracted_jd, f)

def getChatResponse(user_message, user_id, jd_id):
    """Send trancribed user message to chatGPT and return chatGPT answer

    Args:
        user_message (string): The message to send to chatGPT
        user_id (string):
        jd_id (string):

    Returns:
        string: The transcribed user message
    """
    messages = loadMessages(user_id, jd_id)
    messages.append({"role": "user", "content": user_message})
    # Send to chatGPT
    gpt_response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=messages
    )
    parsed_gpt_response = gpt_response['choices'][0]['message']['content']
    # Save messages
    saveMessages(user_message, parsed_gpt_response, user_id, jd_id)

    return parsed_gpt_response


def loadMessages(user_id, jd_id):
    """Load all the interview history from the coressponding jd and user database
    Create chatbot context in the begining of the interview

    Args:
        user_id (string):
        jd_id (string):

    Returns:
        list: A list of dictionary {'role': , 'content': } representing the interview history
    """
    # Check database
    folder_path = 'database/' + jd_id
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)
    folder_path = 'database/' + jd_id + '/' + user_id
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)
    file_path = folder_path + '/interview_history.json'
    if not os.path.exists(file_path):
        with open(file_path, 'w') as file:
            pass

    messages = []
    # Check if database is empty
    empty = os.stat(file_path).st_size == 0
    # If the database is not empty, get all the chat history
    if not empty:
        with open(file_path) as db_file:
            data = json.load(db_file)
            for item in data:
                messages.append(item)
    # If the file is empty, add the context message
    else:
        user_name = getNameFromID(user_id)
        # Get the JD information
        file_path = 'database/' + jd_id + '/extracted_JD.json'
        with open(file_path, 'r') as f:
            jd_info = json.load(f)
            position = jd_info['Position']
            keywords = ' -- '.join(jd_info['Keywords'])
        messages.append(
            {'role': 'system',
             'content': f'You are interviewing the user for a {position} position. Give short response to interviewee answer and ask short questions related to these following keywords: {keywords}. Based on the answer, ask the reviewee to give more information. Your name is John. The user is {user_name}. Keep responses under 30 words and be funny sometimes.'}
        )
    return messages


def saveMessages(user_message, gpt_response, user_id, jd_id):
    """Save the new user message and chatGPT response to the coressponding database file

    Args:
        user_message (string): The most recent user message to save to database
        gpt_response (string): The most recent chatGPT response to save to database
        user_id (string):
        jd_id (string):
    """
    messages = loadMessages(user_id, jd_id)
    if user_message != '':
        messages.append({"role": "user", "content": user_message})
    messages.append({"role": "assistant", "content": gpt_response})
    file_path = 'database/' + jd_id + '/' + user_id + '/interview_history.json'
    with open(file_path, 'w') as f:
        json.dump(messages, f)


def extractJd(jd_content):
    """From the JD content, get information about postion and key requirements

    Args:
        jd_content (string):

    Returns:
        dict {'Position': string, 'Keywords': string}
    """
    # Read prompt
    with open('extract_jd_prompt.txt', 'r') as f:
        base_prompt = f.read()
    message = jd_content + '\n\n' + base_prompt
    message_schema = Schema({
        'Position': And(Use(str)),
        'Keywords': [str]
    })
    check = False
    while not check:
        gpt_response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": message}
            ],
            temperature=0
        )['choices'][0]['message']['content']
        json_gpt_response = json.loads(gpt_response)
        # Confirm if chatGPT return correct answer
        try:
            message_schema.validate(json_gpt_response)
            check = True
        except SchemaError:
            check = False
            print('GPT response does not follow required format!')

    return json_gpt_response


# def text2Speech(text):
#     """Transfrom chatGPT response to audio using ElenvenLabs API

#     Args:
#         text (string): A string to be read

#     Returns:

#     """
#     voice_id = 'ErXwobaYiN019PkySvjV'
#     body = {
#         "text": text,
#         "model_id": "eleven_monolingual_v1",
#         "voice_settings": {
#             "stability": 0,
#             "similarity_boost": 0,
#             "style": 0.5,
#             "use_speaker_boost": True
#         }
#     }
#     headers = {
#         "Content-Type": "application/json",
#         "accept": "audio/mpeg",
#         "xi-api-key": elevenlabs_key
#     }
#     url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

#     try:
#         response = requests.post(url, json=body, headers=headers)
#         if response.status_code == 200:
#             return response.content
#         else:
#             print('Something went wrong!')
#     except Exception as e:
#         print(e)


def text2Speech(text):
    """Transfrom chatGPT response to audio using Google Cloud Text-to-Speech API

    Args:
        text (string): A string to be read

    Returns:

    """
    # Select voice
    voice = texttospeech.VoiceSelectionParams(
        language_code="en-US", 
        name='en-US-Polyglot-1', 
        ssml_gender=texttospeech.SsmlVoiceGender.MALE
    )
    # Select audio configurations
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3
    )
    # Set the text input to be synthesized
    synthesis_input = texttospeech.SynthesisInput(text=text)
    # Perform the text-to-speech request on the text input with the selected voice parameters and audio file type
    response = t2s_client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )

    return response.audio_content


def checkInterviewStatus(user_id, jd_id, max_questions=MAX_QUESTIONS):
    """Check the number of questions have been asked in the interview, stop the interview if the number reaches MAX_QUESTIONS

    Args:
        user_id (string):
        jd_id (string):
        max_questions (int):

    Returns:
        boolean: False if the number of question reach MAX_QUESTIONS, otherwise True
    """
    # Check if history file exists
    exist = checkDatabase(user_id, jd_id, 'message')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')

    message_path = 'database/' + jd_id + '/' + user_id + '/interview_history.json'
    file = open(message_path)
    messages = json.load(file)
    count = 0
    status = True
    for mess in messages:
        if mess['role'] == 'assistant':
            count += 1

    if count >= max_questions:
        status = False

    return status


def generateReport(user_id, jd_id):
    """Generate the evaluation report based on the interview message history

    Args:
        user_id (string):
        jd_id (string):

    Returns:
    """
    # Check if history file exists
    exist = checkDatabase(user_id, jd_id, 'message')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')
    # Get interview history and transform to text
    message_path = 'database/' + jd_id + '/' + user_id + '/interview_history.json'
    file = open(message_path)
    messages = json.load(file)
    conv = ''
    for mess in messages:
        if mess['role'] == 'assistant':
            conv += 'question:' + mess['content'] + '\n'
        elif mess['role'] == 'user':
            conv += 'answer:' + mess['content'] + '\n'

    with open('generate_report_prompt.txt', 'r') as f:
        base_prompt = f.read()
    jd_path = 'database/' + jd_id + '/JD.txt'
    with open(jd_path, 'r') as f:
        jd = f.read()
    message = 'conversation: \n' + conv + '\n\n' + 'job description: \n' + jd + '\n\n' + base_prompt
    message_schema = Schema({
        'communication skill': {
            'score': [And(Use(float))],
            'reason': And(Use(str))
        },
        'general evaluation': {
            'score': [And(Use(float))],
            'reason': And(Use(str))
        },
        'job requirements satisfactory': [{
            'requirement': And(Use(str)),
            'score': [And(Use(float))],
            'reason': And(Use(str))
        }]
    })
    check = False
    while not check:
        gpt_response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": message}
            ],
            temperature=0.3
        )['choices'][0]['message']['content']
        json_gpt_response = json.loads(gpt_response)
        # Confirm if chatGPT return correct answer
        try:
            message_schema.validate(json_gpt_response)
            check = True
        except SchemaError:
            check = False
            print('GPT response does not follow required format!')

    # Fix the score
    json_gpt_response['communication skill']['score'] = np.mean(json_gpt_response['communication skill']['score'])
    json_gpt_response['general evaluation']['score'] = np.mean(json_gpt_response['general evaluation']['score'])
    for item in json_gpt_response['job requirements satisfactory']:
        item['score'] = np.mean(item['score'])
    
    
    report_path = 'database/' + jd_id + '/' + user_id + '/report.json'
    with open(report_path, 'w') as f:
        json.dump(json_gpt_response, f)


def getEvaluationScore(user_id, jd_id):
    """Get the evaluation score for the given user ID

    Args:
        user_id (string):
        jd_id (string):

    Returns:
        float: evaluation score (0 if the report file does not exist)
        str: detailed evaluation ('' if the report file does not exist)
    """
    # Check if report file exists
    exist = checkDatabase(user_id, jd_id, 'report')
    if exist == 0:
        file_path = 'database/' + jd_id + '/' + user_id + '/report.json'
        with open(file_path, 'r') as f:
            report = json.load(f)
        evaluation = report['general evaluation']['reason']
        score_array = []
        for item in report['job requirements satisfactory']:
            score_array.append(item['score'])
        score = np.mean(score_array)
    elif exist == 3:
        score = 0
        evaluation = ''
    else:
        raise Exception(f'Error loading database. Error code: {exist}')
    return score, evaluation


def checkDatabase(user_id=None, jd_id=None, file=None):
    """Check if the corresponding databe exists

    Args:
        user_id (string):
        jd_id (string):
        file (string): the specific file to check ('message', 'report', 'jd')

    Returns:
        int: -1: unknown, 0: exist, 1: wrong JD, 2: wrong user code, 3: file does not exist
    """
    status = -1
    if jd_id != None:
        folder_path = 'database/' + jd_id
        if not os.path.exists(folder_path):
            status = 1
        else:
            if file == 'jd':
                file_path = 'database/' + jd_id + '/JD.txt'
                if not os.path.exists(file_path):
                    status = 3
                else:
                    status = 0
            else:
                if user_id != None:
                    folder_path = 'database/' + jd_id + '/' + user_id
                    if not os.path.exists(folder_path):
                        status = 2
                    else:
                        if file == 'message':
                            message_path = folder_path + '/interview_history.json'
                            if not os.path.exists(message_path):
                                status = 3
                            else:
                                status = 0
                        elif file == 'report':
                            report_path = folder_path + '/report.json'
                            if not os.path.exists(report_path):
                                status = 3
                            else:
                                status = 0
                        elif file == None:
                            status = 0
                        else:
                            print('Invalid file option')
                else:
                    status = 0
    else:
        print('Please enter JD code')

    return status


def getNameFromID(user_id):
    ''' Dummy function for future work
    '''
    # TODO
    return user_id