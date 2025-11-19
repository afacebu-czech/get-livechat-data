import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from tqdm import tqdm
import re

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def export_df_to_csv(list_df):
    os.makedirs("exports", exist_ok=True)
    
    export_map = {
        "users.csv": list_df[0],
        "statistics.csv": list_df[1],
        "threads.csv": list_df[2],
        "thread_events.csv": list_df[3],
        "event_form_fields.csv": list_df[4],
        "transcript_thread_users.csv": list_df[5],
        "visits.csv": list_df[6]
    }

    try:
        for filename, df in export_map.items():
            file_path = os.path.join("exports", filename)
            
            # Check if the file already exists
            file_exists = os.path.isfile(file_path)
            
            # Append if exists, otherwise write headers
            df.to_csv(
                file_path,
                mode='a',
                index=False,
                encoding="utf-8-sig",
                header=not file_exists  # write headers only if first time
            )
    except Exception as e:
        print(f"[ERROR] Failed to export csv: {e}")
    else:
        print("[SUCCESS] DataFrames exported/appended to 'exports/' folder successfully.")
    
def import_json_files():
    folder_path = "raw_data"
    all_data: list[dict] = []

    print("[INFO] Importing all JSON files from 'raw_data/' folder")

    try:
        # ✅ Get all .json files (no prefix filtering)
        json_files = sorted([
            f for f in os.listdir(folder_path)
            if f.endswith(".json")
        ], key=lambda x: int(re.search(r"\d+", x).group()))

        if not json_files:
            print("[ERROR] No JSON files found in 'raw_data/' folder!")
            return []

        for file_name in json_files:
            file_path = os.path.join(folder_path, file_name)
            print(f"  📥 Loading {file_name} ...")

            with open(file_path, "r", encoding="utf-8") as file:
                try:
                    file_data = json.load(file)
                except json.JSONDecodeError:
                    print(f"  ⚠️ Skipping {file_name}: invalid JSON format")
                    continue

                # ✅ Normalize to list of dicts
                if isinstance(file_data, dict):
                    all_data.append(file_data)
                elif isinstance(file_data, list):
                    all_data.extend(file_data)
                else:
                    print(f"  ⚠️ Skipping {file_name}: unexpected JSON structure")
            clear_terminal()

        print(f"[SUCCESS] Imported {len(json_files)} file(s). Total records loaded: {len(all_data)}")
        return all_data

    except Exception as e:
        print(f"[ERROR] Failed to import JSON files: {e}")
        return []
    
def main():
    data = import_json_files()
    if not data:
        print("[ERROR] No data found!")
        return
    
    list_agents = [
        {
           'id': "afacebu.livechat3@gmail.com",
           'name': "Jessa",
           'email': "afacebu.livechat3@gmail.com",
           'type': "agent" 
        },
        {
            'id': "afacebu.livechat1@gmail.com",
            'name': "Debbie",
            'email': "afacebu.livechat1@gmail.com",
            'type': "agent"
        },
        {
            'id': "afacebu.livechat4@gmail.com",
            'name': "Luna",
            'email': "afacebu.livechat4@gmail.com",
            'type': "agent"
        },
        {
            'id': "afacebu.whil2@gmail.com",
            'name': "Vilma",
            'email': "afacebu.whil2@gmail.com",
            'type': "agent"
        }
    ]
    
    df_user = pd.DataFrame(columns=['user_id', 'name', 'email', 'events_seen_up_to', 'type', 'created_at', 'visit', 'group_ids'])
    df_statistics = pd.DataFrame(columns=['user_id', 'chats_count', 'threads_count', 'visits_count', 'page_views_count', 'greetings_accepted_count', 'greetings_converted_count', 'tickets_count', 'tickets_inbox_count', 'tickets_archive_count','tickets_spam_count', 'tickets_trash_count', 'last_visit_started_at'])
    df_threads = pd.DataFrame(columns=['thread_id', 'active', 'created_at', 'queues_duration', 'properties'])
    df_thread_events = pd.DataFrame(columns=['event_id', 'thread_id', 'author_id', 'created_at', 'visibility', 'type', 'text', 'system_message_type', 'form_id', 'form_type'])
    df_event_form_fields = pd.DataFrame(columns=['form_id', 'thread_event_id', 'field_type', 'label', 'answer'])
    df_thread_access_groups = pd.DataFrame(columns=['thread_id', 'group_id'])
    df_customer_visits = pd.DataFrame(columns=['thread_id', 'ip', 'user_agent', 'geolocation'])
    df_transcript_thread_users = pd.DataFrame(columns=['thread_id', 'user_id'])
    df_thread_participants = pd.DataFrame(columns=['thread_id', 'participant_id', 'participant_type', 'joined_at', 'last_seen_at'])
    df_visits = pd.DataFrame(columns=['visit_id', 'user_id', 'previous_visit_started_at', 'start'])
    
    total_transcripts = len(data)
    start_batch_index = 0
    batch_size = 10
    
    for batch_idx, batch_start in enumerate(tqdm(range(start_batch_index, len(data), batch_size), desc="Processing batches", leave=False, unit="batch")):
        batch = data[batch_start: batch_start + batch_size]
        for json in tqdm(batch, desc=f"Processing JSONs in batch {batch_idx + 1}", leave=False, unit="json"):
            for item in tqdm(json.get('chats', []), desc="Extracting chat data", leave=False, unit="chat"):
                users = item.get('users')
                thread = item.get('thread')
                events = thread.get('events')
                    
                if users:
                    for user in users:
                        
                        # USERS
                        try:
                            if user['id']:
                                for agent in list_agents:
                                    if user.get('id') == agent.get('id'):
                                        continue
                                    new_row = {
                                        'user_id': user.get('id'),
                                        'name': user.get('name'),
                                        'email': user.get('email'),
                                        'type': user.get('type'),
                                        'events_seen_up_to': user.get('events_seen_up_to'),
                                        'created_at': user.get('created_at'),
                                        'visit': user.get('visit'),
                                        'group_ids': user.get('group_ids'),
                                    }
                                    df_user = pd.concat([df_user, pd.DataFrame([new_row])], ignore_index=True)
                        except Exception as e:
                            print(f"[ERROR] error processing user: {e}")
                        
                        if user['type']=="customer":
                            visit = user.get('visit')
                            stat = user.get('statistics')
                            
                            # STATISTICS
                            try:
                                new_row = {
                                    'user_id': user.get('id'),
                                    'chats_count': stat.get('chats_count'),
                                    'threads_count': stat.get('threads_count'),
                                    'visits_count': stat.get('visits_count'),
                                    'page_views_count': stat.get('page_views_count'),
                                    'greetings_accepted_count': stat.get('greetings_accepted_count'),
                                    'greetings_converted_count': stat.get('greetings_converted_count'),
                                    'tickets_count': stat.get('tickets_count'),
                                    'tickets_inbox_count': stat.get('tickets_inbox_count'),
                                    'tickets_archive_count': stat.get('tickets_archive_count'),
                                    'tickets_spam_count': stat.get('tickets_spam_count'),
                                    'tickets_trash_count': stat.get('tickets_trash_count'),
                                    'last_visit_started_at': stat.get('last_visit_started_at')
                                }
                                df_statistics = pd.concat([df_statistics, pd.DataFrame([new_row])], ignore_index=True)
                            except Exception as e:
                                print(f"[ERROR] error processing statistics: {e}")
                            
                            # TRANSCRIPT_THREAD_USERS
                            try:
                                new_row = {
                                    'transcript_id': item.get('id'),
                                    'thread_id': thread.get('id'),
                                    'user_id': user.get('id')
                                }
                                df_transcript_thread_users = pd.concat([df_transcript_thread_users, pd.DataFrame([new_row])], ignore_index=True)
                            except Exception as e:
                                print(f"[ERROR] error processing thread_users: {e}")

                            # VISITS
                            try:
                                new_row = {
                                    'visit_id': visit.get('id'),
                                    'user_id': user.get('id'),
                                    'previous_visit_started_at': visit.get('previous_visit_started_at'),
                                    'geolocation': visit.get('geolocation'),
                                    'last_pages': visit.get('last_pages'),
                                    'started_at': visit.get('started_at'),
                                    'ended_at': visit.get('ended_at')
                                }
                                df_visits = pd.concat([df_visits, pd.DataFrame([new_row])], ignore_index=True)
                            except Exception as e:
                                print(f"[ERROR] error processing visits: {e}")
                if thread:
                    
                    # THREADS
                    try:
                        new_row = {
                            'thread_id': thread.get('id'),
                            'active': thread.get('active'),
                            'created_at': thread.get('created_at'),
                            'queues_duration': thread.get('queues_duration'),
                            'properties': thread.get('properties'),
                        }
                        df_threads = pd.concat([df_threads, pd.DataFrame([new_row])], ignore_index=True)
                    except Exception as e:
                        print(f"[ERROR] error processing threads: {e}")
                    
                    if events:
                        try:
                            for event in events:
                                
                                # THREAD_EVENTS
                                try:
                                    new_row = {
                                        'event_id': event.get('id'),
                                        'thread_id': thread.get('id'),
                                        'author_id': None if not event.get('author_id') else event.get('author_id'),
                                        'created_at': event.get('created_at'),
                                        'visibility': event.get('visibility'),
                                        'type': event.get('type'),
                                        'text': None if event.get('type')=="filled_form" else event.get('text'),
                                        'system_message_type': None if event.get('type')!="system_message" else event.get('system_message_type'),
                                        'properties': event.get('properties'),
                                        'form_id': None if event.get('type')!="filled_form" else event.get('form_id'),
                                        'form_type': None if event.get('type')!="filled_form" else event.get('form_type')
                                    }
                                    df_thread_events = pd.concat([df_thread_events, pd.DataFrame([new_row])], ignore_index=True)
                                except Exception as e:
                                    print(f"[ERROR] error processing thread_events: {e}")
                                
                                if event['type']=="filled_form":
                                    fields = event.get('fields')
                                    for field in fields:
                                        
                                        # EVENT_FORM_FIELDS
                                        try:
                                            new_row = {
                                                'form_id': field.get('id'),
                                                'thread_event_id': event.get('id'),
                                                'field_type': field.get('type'),
                                                'label': field.get('label'),
                                                'answer': field.get('answer')
                                            }
                                            df_event_form_fields = pd.concat([df_event_form_fields, pd.DataFrame([new_row])], ignore_index=True)
                                        except Exception as e:
                                            print(f"[ERROR] error processing event_form_fields: {e}")
                        except Exception as e:
                            print(f"[ERROR] error in processing thread lists: {e}")            
        list_df = [df_user, df_statistics, df_threads, df_thread_events, df_event_form_fields, df_transcript_thread_users, df_visits]
        export_df_to_csv(list_df)
    
if __name__ == "__main__":
    main()