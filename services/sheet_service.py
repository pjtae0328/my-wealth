from googleapiclient.discovery import build
import services.auth_service as auth_service

SPREADSHEET_NAME = '자산관리_DB'

def get_services():
    creds = auth_service.get_credentials()
    sheet_service = build('sheets', 'v4', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)
    return sheet_service, drive_service

def get_or_create_db():
    """드라이브에서 DB 스프레드시트를 찾고, 없으면 생성 후 초기 포맷팅을 수행합니다."""
    sheet_service, drive_service = get_services()
    
    # 드라이브 검색
    query = f"name='{SPREADSHEET_NAME}' and mimeType='application/vnd.google-apps.spreadsheet' and trashed=false"
    results = drive_service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
    items = results.get('files', [])
    
    if items:
        return items[0]['id']
    
    # 파일이 없으면 새로 생성
    spreadsheet_body = {
        'properties': {
            'title': SPREADSHEET_NAME
        },
        'sheets': [
            {'properties': {'title': 'Portfolios'}},
            {'properties': {'title': 'Items'}},
            {'properties': {'title': 'Transactions'}},
            {'properties': {'title': 'Dividends'}}
        ]
    }
    
    spreadsheet = sheet_service.spreadsheets().create(body=spreadsheet_body, fields='spreadsheetId').execute()
    spreadsheet_id = spreadsheet.get('spreadsheetId')
    
    # 첫 번째 기본 시트('Sheet1')가 생성될 수 있으므로 기본 시트는 삭제하거나 무시
    # 기본 구조 헤더 추가
    headers = [
        {'range': 'Portfolios!A1:D1', 'values': [['id', 'name', 'rebalance_cycle', 'last_rebalanced']]},
        {'range': 'Items!A1:F1', 'values': [['id', 'portfolio_id', 'name', 'ticker', 'exchange', 'target_ratio']]},
        {'range': 'Transactions!A1:J1', 'values': [['id', 'portfolio_item_id', 'type', 'date', 'shares', 'currency', 'price_per_share', 'exchange_rate', 'total_amount', 'memo']]},
        {'range': 'Dividends!A1:F1', 'values': [['id', 'portfolio_item_id', 'date', 'currency', 'amount', 'exchange_rate']]}
    ]
    
    data = []
    for h in headers:
        data.append({
            'range': h['range'],
            'majorDimension': 'ROWS',
            'values': h['values']
        })
        
    body = {'valueInputOption': 'RAW', 'data': data}
    sheet_service.spreadsheets().values().batchUpdate(spreadsheetId=spreadsheet_id, body=body).execute()
    
    return spreadsheet_id

# 글로벌 캐시
_SPREADSHEET_ID = None

def get_spreadsheet_id():
    global _SPREADSHEET_ID
    if not _SPREADSHEET_ID:
        _SPREADSHEET_ID = get_or_create_db()
    return _SPREADSHEET_ID

def read_sheet(range_name):
    sheet_service, _ = get_services()
    sid = get_spreadsheet_id()
    result = sheet_service.spreadsheets().values().get(spreadsheetId=sid, range=range_name).execute()
    return result.get('values', [])

def append_row(range_name, row_data):
    sheet_service, _ = get_services()
    sid = get_spreadsheet_id()
    body = {'values': [row_data]}
    result = sheet_service.spreadsheets().values().append(
        spreadsheetId=sid, range=range_name,
        valueInputOption='USER_ENTERED', body=body).execute()
    return result

def update_row(range_name, row_data):
    sheet_service, _ = get_services()
    sid = get_spreadsheet_id()
    body = {'values': [row_data]}
    result = sheet_service.spreadsheets().values().update(
        spreadsheetId=sid, range=range_name,
        valueInputOption='USER_ENTERED', body=body).execute()
    return result

def clear_row(range_name):
    # 삭제를 위해 빈 값으로 덮어씌움 (실제 Row 삭제는 batchUpdate 필요)
    sheet_service, _ = get_services()
    sid = get_spreadsheet_id()
    body = {'values': [[''] * 20]} # 임의의 긴 빈 배열
    sheet_service.spreadsheets().values().update(
        spreadsheetId=sid, range=range_name,
        valueInputOption='USER_ENTERED', body=body).execute()
