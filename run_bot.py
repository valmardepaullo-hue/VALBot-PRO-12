"""
Script para iniciar o VALBot v12.0 com Dashboard Integrado
"""
import os
import sys
import webbrowser
import time
from threading import Thread
from http.server import HTTPServer, SimpleHTTPRequestHandler

# Configurar as variáveis de ambiente
# Se não estiverem definidas, usa valores padrão (para desenvolvimento local)
if not os.getenv('FOOTBALL_API_KEY'):
    os.environ['FOOTBALL_API_KEY'] = 'c15aea7dad2591c08a64bc0c43b58df5'
if not os.getenv('THE_ODDS_API_KEY'):
    os.environ['THE_ODDS_API_KEY'] = 'a7665f51a922b0799a61f3b0be19fe74'
if not os.getenv('OPENWEATHER_API_KEY'):
    os.environ['OPENWEATHER_API_KEY'] = '418d4d59295474635f348f17478251dd'
if not os.getenv('TELEGRAM_BOT_TOKEN'):
    os.environ['TELEGRAM_BOT_TOKEN'] = '8489705648:AAFqI0E75PeHpTEi1NkinWoPm5HZvdwp4us'
if not os.getenv('TELEGRAM_CHAT_ID'):
    os.environ['TELEGRAM_CHAT_ID'] = '6024795070'
if not os.getenv('WEATHER_API_KEY'):
    os.environ['WEATHER_API_KEY'] = '5c5ad6a98463434690e32356250209'

# Servidor HTTP para o dashboard
class DashboardHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Detecta o diretório do dashboard automaticamente
        script_dir = os.path.dirname(os.path.abspath(__file__))
        dashboard_dir = os.path.join(script_dir, 'dashboard')
        
        # Se não existir, tenta no diretório pai
        if not os.path.exists(os.path.join(dashboard_dir, 'index_v9.html')):
            parent_dir = os.path.dirname(script_dir)
            dashboard_dir = os.path.join(parent_dir, 'VALBot-PRO-84', 'dashboard')
        
        # Salva o dashboard_dir para uso posterior
        self.dashboard_dir = dashboard_dir
        super().__init__(*args, directory=dashboard_dir, **kwargs)
    
    def log_message(self, format, *args):
        # Silenciar logs do servidor HTTP
        pass
    
    def do_GET(self):
        # Intercepta requisições para data.json e força cache-busting
        if self.path.startswith('/data.json'):
            try:
                data_path = os.path.join(self.dashboard_dir, 'data.json')
                if os.path.exists(data_path):
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                    self.send_header('Pragma', 'no-cache')
                    self.send_header('Expires', '0')
                    self.end_headers()
                    with open(data_path, 'rb') as f:
                        self.wfile.write(f.read())
                    return
            except Exception as e:
                print(f"[ERRO] Erro ao servir data.json: {e}")
        
        # Para outras requisições, usa o comportamento padrão
        super().do_GET()

def start_dashboard_server(port=5000):
    """Inicia servidor HTTP para o dashboard."""
    try:
        # Detecta e exibe o diretório do dashboard
        script_dir = os.path.dirname(os.path.abspath(__file__))
        dashboard_dir = os.path.join(script_dir, 'dashboard')
        
        if not os.path.exists(os.path.join(dashboard_dir, 'index_v9.html')):
            parent_dir = os.path.dirname(script_dir)
            dashboard_dir = os.path.join(parent_dir, 'VALBot-PRO-84', 'dashboard')
        
        print(f"[INFO] Diretorio do dashboard: {dashboard_dir}")
        print(f"[INFO] Arquivo index_v9.html existe: {os.path.exists(os.path.join(dashboard_dir, 'index_v9.html'))}")
        
        server = HTTPServer(('localhost', port), DashboardHandler)
        print(f"[SERVIDOR] Dashboard disponivel em: http://localhost:{port}/index_v9.html")
        server.serve_forever()
    except OSError:
        print(f"[AVISO] Porta {port} ja em uso, tentando {port+1}...")
        start_dashboard_server(port+1)
    except Exception as e:
        print(f"[ERRO] Erro ao iniciar dashboard: {e}")

def open_dashboard(port=5000):
    """Abre o dashboard no navegador."""
    time.sleep(2)  # Aguarda servidor iniciar
    url = f"http://localhost:{port}/index_v9.html"
    print(f"[BROWSER] Abrindo dashboard no navegador...")
    try:
        webbrowser.open(url)
        print(f"[OK] Dashboard aberto: {url}")
    except Exception as e:
        print(f"[AVISO] Nao foi possivel abrir o navegador automaticamente")
        print(f"[INFO] Acesse manualmente: {url}")

# Importar e executar o main
if __name__ == "__main__":
    print("="*80)
    print("[BOT] VAL.Bot v12.0 - Inicializando...")
    print("="*80)
    
    # Adicionar o diretório do VALBot ao path
    sys.path.insert(0, os.path.dirname(__file__))
    
    # Iniciar servidor do dashboard em background
    dashboard_thread = Thread(target=start_dashboard_server, daemon=True)
    dashboard_thread.start()
    
    # Abrir dashboard no navegador
    browser_thread = Thread(target=open_dashboard, daemon=True)
    browser_thread.start()
    
    print("[OK] Dashboard iniciado")
    print("[DASHBOARD] Acesse: http://localhost:5000/index_v9.html")
    print("="*80)
    print()
    
    # Importar e executar o main
    import main
    
    # Executar o loop principal
    try:
        main.main()
    except KeyboardInterrupt:
        print("\n[STOP] Bot interrompido pelo usuario")
    except Exception as e:
        print(f"[ERRO] Erro fatal: {e}")
        raise

