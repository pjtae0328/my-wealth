import os
import threading
import socket
import webview
from app import create_app
import services.auth_service as auth_service

def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return s.getsockname()[1]

def run_server(app, port):
    app.run(host='127.0.0.1', port=port, debug=False, use_reloader=False)

def main():
    print("구글 로그인을 확인합니다...")
    try:
        # 인증을 먼저 수행합니다. token.json이 없으면 기본 브라우저가 열립니다.
        auth_service.get_credentials()
    except Exception as e:
        print(f"인증 오류: {e}")
        return

    print("인증 완료. DB(스프레드시트) 연동 준비 중...")
    from services.sheet_service import get_or_create_db
    get_or_create_db()

    app = create_app()
    port = find_free_port()
    
    # Flask 서버를 백그라운드 스레드에서 실행
    server_thread = threading.Thread(target=run_server, args=(app, port), daemon=True)
    server_thread.start()
    
    print(f"서버가 포트 {port}에서 실행 중입니다. UI 창을 엽니다.")
    
    # 창 생성 (웹뷰)
    # webview가 닫히면 메인 스레드가 종료되면서 daemon=True인 Flask 스레드도 함께 종료됩니다.
    webview.create_window(
        title='자산관리 프로그램 (My Wealth)',
        url=f'http://127.0.0.1:{port}/',
        width=1200,
        height=800,
        min_size=(800, 600)
    )
    webview.start()

if __name__ == '__main__':
    main()
