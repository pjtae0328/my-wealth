import uuid
from services.sheet_service import read_sheet, append_row, update_row

def get_all(sheet_name):
    rows = read_sheet(f"{sheet_name}!A:Z")
    if not rows or len(rows) < 2:
        return []
    headers = rows[0]
    data = []
    for r in rows[1:]:
        # 빈 로우 무시
        if not r or not r[0]:
            continue
        row_dict = {}
        for i, header in enumerate(headers):
            row_dict[header] = r[i] if i < len(r) else None
        data.append(row_dict)
    return data

def get_by_id(sheet_name, id_val):
    rows = read_sheet(f"{sheet_name}!A:Z")
    if not rows or len(rows) < 2:
        return None
    headers = rows[0]
    for i, r in enumerate(rows[1:], start=2):
        if r and r[0] == str(id_val):
            row_dict = {}
            for j, header in enumerate(headers):
                row_dict[header] = r[j] if j < len(r) else None
            return row_dict, i
    return None, -1

def insert(sheet_name, data_dict):
    rows = read_sheet(f"{sheet_name}!A1:Z1")
    if not rows:
        return None
    headers = rows[0]
    
    new_id = str(uuid.uuid4().int)[:8] # 단순한 숫자형 ID
    data_dict['id'] = new_id
    
    row_data = []
    for h in headers:
        row_data.append(str(data_dict.get(h, '')))
        
    append_row(f"{sheet_name}!A:A", row_data)
    return data_dict

def update(sheet_name, id_val, data_dict):
    _, row_idx = get_by_id(sheet_name, id_val)
    if row_idx == -1:
        return False
        
    rows = read_sheet(f"{sheet_name}!A1:Z1")
    headers = rows[0]
    
    row_data = []
    for h in headers:
        row_data.append(str(data_dict.get(h, '')))
        
    update_row(f"{sheet_name}!A{row_idx}", row_data)
    return True

def delete(sheet_name, id_val):
    from services.sheet_service import clear_row
    _, row_idx = get_by_id(sheet_name, id_val)
    if row_idx != -1:
        clear_row(f"{sheet_name}!A{row_idx}:Z{row_idx}")
        return True
    return False
