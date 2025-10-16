# TESTE_SISTEMA_ORIGINAL.py
# Teste para verificar se o sistema original está funcionando

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from main import monitor, games_today, sent_bets

def test_telegram():
    """Testa se o Telegram está funcionando"""
    if not monitor:
        print("❌ Monitor não inicializado")
        return False
    
    try:
        # Testa envio de mensagem simples
        success = monitor.send_telegram_message("🧪 TESTE - Sistema funcionando!")
        if success:
            print("✅ Telegram funcionando")
            return True
        else:
            print("❌ Falha no envio do Telegram")
            return False
    except Exception as e:
        print(f"❌ Erro no Telegram: {e}")
        return False

def test_games():
    """Testa se há jogos carregados"""
    print(f"📊 Jogos carregados: {len(games_today)}")
    print(f"📊 Apostas enviadas: {len(sent_bets)}")
    
    if games_today:
        print("✅ Jogos carregados")
        return True
    else:
        print("❌ Nenhum jogo carregado")
        return False

if __name__ == "__main__":
    print("🧪 TESTANDO SISTEMA ORIGINAL")
    print("=" * 40)
    
    telegram_ok = test_telegram()
    games_ok = test_games()
    
    if telegram_ok and games_ok:
        print("✅ Sistema original funcionando!")
    else:
        print("❌ Problema identificado")

