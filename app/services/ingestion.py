import json
import pandas as pd
from sqlalchemy.orm import Session
from app.models import Person, SourceRecord
from app.services.matching import normalize_name, normalize_email, normalize_phone, determine_match

def process_dataframe(df: pd.DataFrame, source_name: str, db: Session, field_map: dict):
    """
    Processes a dataframe and ingests it into the database with entity resolution.
    field_map tells us which column corresponds to 'name', 'email', 'phone'.
    """
    new_people = 0
    matched_people = 0
    records_processed = 0
    
    # Load all existing persons for matching
    existing_persons = db.query(Person).all()
    
    for index, row in df.iterrows():
        # Handle completely empty rows
        if row.isna().all():
            continue
            
        records_processed += 1
        
        # Extract fields based on mapping
        raw_name = str(row.get(field_map.get('name', ''))) if field_map.get('name') in df.columns else ""
        raw_email = str(row.get(field_map.get('email', ''))) if field_map.get('email') in df.columns else ""
        raw_phone = str(row.get(field_map.get('phone', ''))) if field_map.get('phone') in df.columns else ""
        
        # Handle corrupted rows like header repetition or shifted columns
        if raw_phone == 'Phone Number' or raw_phone == 'Phone':
            continue
            
        # Basic email validation (shift corruption check)
        if raw_email and '@' not in raw_email and not pd.isna(row.get(field_map.get('email'))):
            raw_email = "" # clear invalid email
        
        norm_name = normalize_name(raw_name) if raw_name and raw_name != 'nan' else ""
        norm_email = normalize_email(raw_email) if raw_email and raw_email != 'nan' else ""
        norm_phone = normalize_phone(raw_phone) if raw_phone and raw_phone != 'nan' else ""
        
        if not norm_name and not norm_email and not norm_phone:
            continue # No identifying information
            
        current_entity = {
            'name': norm_name,
            'email': norm_email,
            'phone': norm_phone
        }
        
        # Match against existing persons
        match_found = None
        for ep in existing_persons:
            ep_dict = {
                'name': normalize_name(ep.name),
                'email': normalize_email(ep.email),
                'phone': normalize_phone(ep.phone)
            }
            if determine_match(current_entity, ep_dict):
                match_found = ep
                break
                
        if match_found:
            person_id = match_found.id
            matched_people += 1
            # Update canonical info if missing in DB but present in new record
            updated = False
            if not match_found.email and norm_email:
                match_found.email = norm_email
                updated = True
            if not match_found.phone and norm_phone:
                match_found.phone = norm_phone
                updated = True
            if updated:
                db.add(match_found)
                db.commit()
                db.refresh(match_found)
        else:
            # Create new person
            new_person = Person(
                name=raw_name if raw_name and raw_name != 'nan' else norm_name,
                email=norm_email if norm_email else None,
                phone=norm_phone if norm_phone else None
            )
            db.add(new_person)
            db.commit()
            db.refresh(new_person)
            person_id = new_person.id
            existing_persons.append(new_person)
            new_people += 1
            
        # Create source record
        row_dict = row.to_dict()
        # Clean dict to ensure it can be JSON serialized
        clean_dict = {str(k): (str(v) if not pd.isna(v) else None) for k, v in row_dict.items()}
        
        source_record = SourceRecord(
            person_id=person_id,
            source_name=source_name,
            source_record_id=str(index),
            raw_data=json.dumps(clean_dict)
        )
        db.add(source_record)
        db.commit()

    return records_processed, new_people, matched_people
