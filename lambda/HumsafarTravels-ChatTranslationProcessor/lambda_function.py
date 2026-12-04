import json
import boto3
import os
import re
import time

# Initialize AWS SDK clients outside handler for connection reuse
translate_client = boto3.client('translate')
comprehend_client = boto3.client('comprehend')
dynamodb = boto3.resource('dynamodb')

TABLE_NAME = os.environ.get('LANGUAGE_TABLE', 'HumsafarTravels-ChatLanguagePreference')

# Regex patterns for Script Detection
URDU_CHARS = re.compile(r'[\u067e\u0686\u0698\u06af\u0679\u0686\u0688\u0691\u06ba\u06d2\u06c1]')
ARABIC_CHARS = re.compile(r'[\u0623\u0625\u0622\u0629\u0649\u064e\u064f\u0650\u0651\u0652]')
CHINESE_CHARS = re.compile(r'[\u4e00-\u9fff]')  # CJK Unified Ideographs

def get_translate_code(lang_code):
    """Normalize language codes for Amazon Translate."""
    lang_code = str(lang_code).lower()
    if lang_code in ['zh', 'zh-cn', 'zh-hans']:
        return 'zh'
    if lang_code in ['zh-tw', 'zh-hant']:
        return 'zh-TW'
    return lang_code

def refine_language_detection(text):
    """Detect language with script overrides for Chinese, Arabic, and Urdu."""
    if CHINESE_CHARS.search(text):
        return 'zh'

    try:
        comp_response = comprehend_client.detect_dominant_language(Text=text)
        languages = comp_response.get('Languages', [])
        
        if languages:
            top_lang = languages[0]['LanguageCode']
            base_lang = top_lang.split('-')[0].lower()
            
            if base_lang == 'zh':
                return 'zh'

            if base_lang in ['ar', 'ur']:
                if URDU_CHARS.search(text):
                    return 'ur'
                elif ARABIC_CHARS.search(text):
                    return 'ar'
            return base_lang
    except Exception as e:
        print(f"Comprehend Error: {e}")

    try:
        res = translate_client.translate_text(
            Text=text,
            SourceLanguageCode='auto',
            TargetLanguageCode='en'
        )
        source_lang = res.get('SourceLanguageCode', 'en')
        base_source = source_lang.split('-')[0].lower()
        if base_source == 'zh':
            return 'zh'
        return base_source
    except Exception as e:
        print(f"Translate Detection Error: {e}")
        return 'en'

def lambda_handler(event, context):
    print("Event Received:", json.dumps(event))
    
    chat_content = event.get('chatContent', {})
    content = chat_content.get('content', '')
    content_type = chat_content.get('contentType', 'text/plain')
    role = chat_content.get('participantRole', '')
    contact_id = chat_content.get('contactId', '')
    
    if role == 'SYSTEM' or not content:
        return {"status": "APPROVED"}
    
    table = dynamodb.Table(TABLE_NAME)
    final_content = content

    try:
        # 1. CUSTOMER MESSAGES
        if role == 'CUSTOMER':
            detected_lang = refine_language_detection(content)
            print(f"Detected Lang: '{detected_lang}' for ContactId: '{contact_id}'")
            
            ttl_timestamp = int(time.time()) + 86400
            try:
                table.put_item(
                    Item={
                        'ContactId': contact_id,
                        'LanguageCode': detected_lang,
                        'ExpirationTime': ttl_timestamp
                    }
                )
            except Exception as db_err:
                print(f"DynamoDB Write Error: {db_err}")

            if detected_lang != 'en':
                translate_src_code = get_translate_code(detected_lang)
                try:
                    translation = translate_client.translate_text(
                        Text=content,
                        SourceLanguageCode=translate_src_code,
                        TargetLanguageCode='en'
                    )
                    translated_text = translation.get('TranslatedText', content)
                    # Using **ZH:** bold format so Markdown does NOT hide it as a link definition
                    final_content = f"**{detected_lang.upper()}:** {content}\n**EN:** {translated_text}"
                except Exception as tr_err:
                    print(f"Translate Error (Customer): {tr_err}")
                    final_content = f"**{detected_lang.upper()}:** {content}"

        # 2. AGENT MESSAGES
        elif role == 'AGENT':
            target_lang = 'en'
            try:
                response = table.get_item(Key={'ContactId': contact_id})
                target_lang = response.get('Item', {}).get('LanguageCode', 'en')
            except Exception as db_err:
                print(f"DynamoDB Read Error: {db_err}")

            print(f"Agent replying to target language: '{target_lang}'")

            if target_lang != 'en':
                translate_tgt_code = get_translate_code(target_lang)
                
                # Check if agent typed in Chinese directly vs English
                agent_msg_lang = refine_language_detection(content)
                src_code = 'auto' if agent_msg_lang != 'en' else 'en'

                try:
                    translation = translate_client.translate_text(
                        Text=content,
                        SourceLanguageCode=src_code,
                        TargetLanguageCode=translate_tgt_code
                    )
                    translated_text = translation.get('TranslatedText', content)
                    if translated_text:
                        final_content = f"**EN:** {content}\n**{target_lang.upper()}:** {translated_text}"
                    else:
                        final_content = content
                except Exception as tr_err:
                    print(f"Translate Error (Agent): {tr_err}")
                    final_content = content

        return {
            "status": "PROCESSED",
            "result": {
                "processedChatContent": {
                    "content": final_content,
                    "contentType": content_type
                }
            }
        }

    except Exception as e:
        print(f"Unhandled Lambda Processing Error: {str(e)}")
        return {
            "status": "APPROVED",
            "result": {
                "processedChatContent": {
                    "content": content,
                    "contentType": content_type
                }
            }
        }
