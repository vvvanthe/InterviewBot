from fastapi import FastAPI, UploadFile,Form, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from schema import Schema, And, Use, Optional, SchemaError
from dotenv import load_dotenv
import openai
import os
import json
import requests

load_dotenv()

openai.api_key = os.getenv('OPEN_AI_KEY')
elevenlabs_key = os.getenv('ELEVENLABS_KEY')

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_QUESTIONS = 20







chat_history = ["Hello, Henry and welcome to AI interview. My name is John, a virtual agent. I'm here to conduct a fair and insightful interview, designed to help us understand your skills, experiences, and qualifications better. Relax, take a deep breath, and feel free to respond as you would in a typical interview. I'm here to listen and learn from you. Are you ready to begin?",
                "Great! Let's start with the first keyword - Bachelor's or higher degree in computer science. Can you tell me about your educational background and how it relates to computer science?",
                "Impressive, Henry! It seems like you've invested a lot of time and effort into your education. Let's move on to the next keyword - 1 year experience. Can you tell me about your experience in the field of machine learning and how you've applied your knowledge in a practical setting?",
                "That's great to hear, Henry! Even though you haven't worked professionally, your hands-on experience during your master's program will greatly contribute to your understanding of machine learning. Now, let's talk about machine learning model development. Can you share a project where you developed a machine learning model from start to finish, including the selection of algorithms and evaluation of results?",
                "That's fantastic, Henry! Using YOLOv4 for object detection and the Hungarian algorithm for tracking shows your ability to choose and implement suitable algorithms for specific tasks. Let's move on to the next keyword - Python or R. Which programming language do you prefer using for machine learning tasks, and why?",
                "Absolutely, Henry! Python's user-friendly syntax and extensive library support make it a popular choice for machine learning tasks. Now, let's talk about machine learning frameworks. Could you tell me which machine learning frameworks you have experience working with and how you've utilized them in your projects?",
                "Certainly, Henry! Which machine learning frameworks have you used in your projects, and how have you utilized them to develop and implement machine learning models?",
                "Great to hear, Henry! TensorFlow is a widely-used and powerful framework for machine learning. Having some familiarity with PyTorch is also beneficial, as it gives you flexibility in choosing frameworks for different projects. Now let's talk about data preprocessing. How do you approach data preprocessing tasks before applying machine learning algorithms?",
                "Excellent, Henry! Data cleaning, label modification, and addressing outliers and data imbalance are important steps in ensuring the quality and reliability of your machine learning models. Now, let's focus on problem-solving skills. Can you give me an example of a challenging problem you encountered during a machine learning project, and how you approached and solved it?",
                "No worries, Henry! Sometimes, we forget about the challenges we've encountered when put on the spot. That's absolutely fine. Let's move on to the last keyword - communication skills. In your previous experiences, how have you effectively communicated your machine learning ideas, methodologies, and results to non-technical stakeholders?",
                "That's a great approach, Henry! Collaborating with team members and having regular meetings to share progress and address challenges not only demonstrates your effective communication skills but also highlights your ability to work well in a team. Oh, I think our meeting is long enough. Thank you, Henry, for sharing your valuable insights and experiences with us today. We'll now conclude this interview, and our team will carefully review your responses. If you have any additional information to share or questions about the next steps, please don't hesitate to reach out. Your time and effort are greatly appreciated, and we look forward to the possibility of having you join our team. Have a wonderful day!"]



count = 0






@app.get("/")
async def root():
    return {"message": "Hello World"}


# Candidate side
@app.post("/start_interview")
async def startInterview(user_id:  str = Form(...), jd_id:  str = Form(...)):
    # print("Received user_id:", user_id)
    # print("Received jd_id:", jd_id)
    # user_name = getNameFromID(user_id)
    # first_message = f'Hello, {user_name} and welcome to AI interview. My name is John, a virtual agent. I\'m here to conduct a fair and insightful interview, designed to help us understand your skills, experiences, and qualifications better. Relax, take a deep breath, and feel free to respond as you would in a typical interview. I\'m here to listen and learn from you. Are you ready to begin?'
    # saveMessages('', first_message, user_id, jd_id)
    audio_output = text2Speech(chat_history[0])
    # print(chat_history[0])
    global count 
    count += 1

    def iterfile():
        yield audio_output

    return StreamingResponse(iterfile(), media_type="audio/mpeg")


@app.post("/stop_interview")
async def stopInterview(user_id:  str = Form(...), jd_id:  str = Form(...)):
    generateReport(user_id, jd_id)
    return {"message": "Evaluation report generated successfully"}


@app.post("/post_audio")
async def postAudio(user_id:  str = Form(...), jd_id:  str = Form(...)):
    # print("Received user_id:", user_id)
    # print("Received jd_id:", jd_id)
    # # print(file.file)
    # user_message = transcribeAudio(file)
    # status = checkInterviewStatus(user_id, jd_id)
    # if status:
    global count
    chat_response = chat_history[count]
    count += 1
    # else:
    #     user_name = getNameFromID(user_id)
    #     chat_response = f'Oh, I think our meeting is long enough. Thank you, {user_name}, for sharing your valuable insights and experiences with us today. We\'ll now conclude this interview, and our team will carefully review your responses. If you have any additional information to share or questions about the next steps, please don\'t hesitate to reach out. Your time and effort are greatly appreciated, and we look forward to the possibility of having you join our team. Have a wonderful day!'
    #     saveMessages('', chat_response, user_id, jd_id)

    audio_output = text2Speech(chat_response)

    def iterfile():
        yield audio_output

    return StreamingResponse(iterfile(), media_type="audio/mpeg")


@app.post("/get_interview_status")
async def getInterviewStatus(user_id:  str = Form(...), jd_id:  str = Form(...)):
    status = checkInterviewStatus(user_id, jd_id)
    return status



# @app.get("/clear")
# async def clearHistory():
#     file = 'database.json'
#     open(file, 'w')
#     return {"message": "Chat history has been cleared"}



# Interviewer side
@app.post("/upload_jd")
async def postJD(file: UploadFile):
    jd_file = open(file.filename, 'rb')
    jd_id = file.filename.split('.')[0]
    data = jd_file.readlines()
    # Check the database
    folder_path = 'database/' + jd_id
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)
    file_path = folder_path + '/JD.txt'
    with open(file_path, 'w') as f:
        for line in data:
            clean_line = line.strip().decode('utf-8')
            f.write(f'{clean_line}\n')
    
    return {"message": "Upload JD successfully!"}


@app.post("/request_jd")
async def requestJD():
    jd_list = os.listdir('./database')
    return jd_list

#jd_file: str = Form(...)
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
            candidate_list.append(item)
    return candidate_list


@app.post("/request_report")
async def requestReport(jd_id:  str = Form(...), user_id: str = Form(...)):
    # Check if the report file exist
    exist = checkDatabase(user_id=user_id, jd_id=jd_id, file='report')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')
    
    report_path = 'database/' + jd_id +'/' + user_id + '/report.json'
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
    # audio_file = open(file.filename, "rb")
    print(file)
    audio_file = file
    transcript = openai.Audio.transcribe("whisper-1", audio_file)
    # print(transcript)
    return transcript['text']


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
        jd_info = extractJd(jd_id)
        position = jd_info['Position']
        keywords = ' -- '.join(jd_info['Keywords'])
        messages.append(
            {'role': 'system', 'content': f'You are interviewing the user for a {position} position. Ask 1 or 2 short questions for each following keywords: {keywords}. Ask the reviewee to give more information where needed. The questions should be relevant to a {position}. Your name is John. The user is {user_name}. Keep responses under 30 words and be funny sometimes.'}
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


def extractJd(jd_id):
    """Read the JD file to get information about postion and key requirements

    Args:
        jd_id (string): 

    Returns:
        dict {'Position': string, 'Keywords': string}
    """
    # Check if JD file exists
    exist = checkDatabase(jd_id=jd_id, file='jd')
    if exist != 0:
        raise Exception(f'Error loading database. Error code: {exist}')
        
    file_path = 'database/' + jd_id + '/JD.txt'
    with open(file_path, 'r') as f:
        jd = f.read()
    # Read prompt
    with open('extract_jd_prompt.txt', 'r') as f:
        base_prompt = f.read()
    message = jd + '\n\n' + base_prompt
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


def text2Speech(text):
    """Transfrom chatGPT response to audio using ElenvenLabs API

    Args:
        text (string): A string to be read

    Returns:
        
    """
    voice_id = 'ErXwobaYiN019PkySvjV'
    body = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0,
            "similarity_boost": 0,
            "style": 0.5,
            "use_speaker_boost": True
        }
    }
    headers = {
        "Content-Type": "application/json",
        "accept": "audio/mpeg",
        "xi-api-key": elevenlabs_key
    }
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

    try:
        response = requests.post(url, json=body, headers=headers)
        if response.status_code == 200:
            return response.content
        else:
            print('Something went wrong!')
    except Exception as e:
        print(e)


def checkInterviewStatus(user_id, jd_id):
    """Check the number of questions have been asked in the interview, stop the interview if the number reaches MAX_QUESTIONS

    Args:
        user_id (string):
        jd_id (string):
    
    Returns:
        boolean: False if the number of question reach MAX_QUESTIONS, otherwise True
    """
    # Check if history file exists
    # exist = checkDatabase(user_id, jd_id, 'message')
    # if exist != 0:
    #     raise Exception(f'Error loading database. Error code: {exist}')
    
    # message_path = 'database/' + jd_id +'/' + user_id + '/interview_history.json'
    # file = open(message_path)
    # messages = json.load(file)
    # count = 0
    status = True
    # for mess in messages:
    #     if mess['role'] == 'assistant':
    #         count += 1 
    global count 
    if count >= len(chat_history) - 1:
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
    message_path = 'database/' + jd_id +'/' + user_id + '/interview_history.json'
    file = open(message_path)
    messages = json.load(file)
    conv = ''
    for mess in messages:
        if mess['role'] == 'assistant':
            conv += 'question:' + mess['content'] + '\n'
        elif mess['role'] == 'user':
            conv += 'answer:' + mess['content'] + '\n'
    
    with open('generate_report.txt', 'r') as f:
        base_prompt = f.read()
    jd_path = 'database/' + jd_id + '/JD.txt'
    with open(jd_path, 'r') as f:
        jd = f.read()
    message = 'conversation: \n' + conv + '\n\n' +  'job description: \n' + jd + '\n\n' + base_prompt
    message_schema = Schema({
        'communication skill': {
            'score': And(Use(float)),
            'reason': And(Use(str))
        },
        'job requirements satisfactory': [{
            'requirement': And(Use(str)),
            'score': And(Use(float)),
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
    
    report_path = 'database/' + jd_id +'/' + user_id + '/report.json'
    with open(report_path, 'w') as f:
        json.dump(json_gpt_response, f)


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