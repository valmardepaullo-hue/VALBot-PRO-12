# main.py - VAL.Bot PRO 8.3 (BettingAnalyzer v8.3 + LeagueStatsCollector integrado)
import os
import time
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import csv
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
import logging

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# === Módulos principais ===
from modules.betting.betting_analyzer import BettingAnalyzer, BetPick
from modules.data_collection.weather_api import WeatherAPI
from models.betting_models import betting_models
from modules.data_collection.league_stats_collector import LeagueStatsCollector
from modules.monitoring.result_monitor import ResultMonitor
from modules.monitoring.logger import log_bet_suggestion, init_log
from modules.data_collection.team_stats_collector import TeamStatsCollector
from modules.monitoring.report import generate_daily_report
from modules.ml.model_trainer import train_model
from modules.pre_match.pre_match_validator import PreMatchValidator

# === NOVAS MELHORIAS v12.1 - Sistema Premium ===
from modules.monitoring.result_tracker import ResultTracker, check_results_daily
from modules.testing.backtester import Backtester, run_quick_backtest
from modules.bankroll.kelly_manager import KellyManager, calculate_stake_for_bet
from modules.monitoring.smart_alerts import SmartAlerts, send_special_alert
from modules.analysis.bet_explainer import BetExplainer, explain_bet_simple

# === Timezone do Brasil ===
TZ_BR = ZoneInfo("America/Sao_Paulo")


def now_br():
    """Retorna datetime atual no timezone do Brasil"""
    return datetime.now(TZ_BR)


def utc_to_br(dt):
    """Converte datetime UTC para timezone do Brasil"""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(TZ_BR)


def is_g4_vs_z4(home_position, away_position):
    """Verifica se é G4 vs Z4 (4 primeiros vs 4 últimos)"""
    if not home_position or not away_position:
        return False
    
    try:
        # Converte para int se necessário
        home_pos = int(home_position)
        away_pos = int(away_position)
        
        # G4 vs Z4: um time nos 4 primeiros e outro nos 4 últimos
        home_g4 = home_pos <= 4
        away_g4 = away_pos <= 4
        home_z4 = home_pos >= 17  # Assumindo liga de 20 times
        away_z4 = away_pos >= 17
        
        return (home_g4 and away_z4) or (away_g4 and home_z4)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ Erro ao verificar G4 vs Z4: home={home_position}, away={away_position}")
        return False


# === Chaves (variáveis de ambiente) ===
FOOTBALL_API_KEY = os.getenv("FOOTBALL_API_KEY")
THE_ODDS_API_KEY = os.getenv("THE_ODDS_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not FOOTBALL_API_KEY:
    logger.error("❌ FOOTBALL_API_KEY não configurada!")
    exit(1)

# === Inicialização ===
try:
    analyzer = BettingAnalyzer(FOOTBALL_API_KEY, THE_ODDS_API_KEY)
    weather_api = WeatherAPI(
        OPENWEATHER_API_KEY) if OPENWEATHER_API_KEY else None
    monitor = ResultMonitor(TELEGRAM_BOT_TOKEN,
                            TELEGRAM_CHAT_ID) if TELEGRAM_BOT_TOKEN else None
    league_collector = LeagueStatsCollector(FOOTBALL_API_KEY)
    pre_validator = PreMatchValidator(analyzer, weather_api, THE_ODDS_API_KEY)
    logger.info("✅ Módulos inicializados com sucesso")
    logger.info("✅ PreMatchValidator inicializado")
except Exception as e:
    logger.error(f"❌ Erro ao inicializar módulos: {e}")
    exit(1)

# === Inicialização das Melhorias v12.1 ===
try:
    # 1. Tracking de Resultados
    result_tracker = ResultTracker(FOOTBALL_API_KEY)
    logger.info("✅ v12.1: ResultTracker inicializado")
    
    # 2. Gestão de Banca Kelly Criterion
    kelly_manager = KellyManager(initial_bankroll=1000.0, kelly_fraction=0.25)
    kelly_manager.load_state()  # Carrega estado salvo se existir
    logger.info(f"✅ v12.1: KellyManager inicializado - Banca: R$ {kelly_manager.current_bankroll:.2f}")
    
    # 3. Alertas Inteligentes
    smart_alerts = SmartAlerts(monitor)  # Usa o monitor do Telegram
    logger.info("✅ v12.1: SmartAlerts inicializado")
    
    # 4. Explicador de Apostas (Explainable AI)
    bet_explainer = BetExplainer()
    logger.info("✅ v12.1: BetExplainer inicializado")
    
    logger.info("🎉 Todas as melhorias v12.1 PREMIUM carregadas com sucesso!")
    
except Exception as e:
    logger.warning(f"⚠️ Erro ao carregar melhorias v12.1: {e}")
    logger.warning("⚠️ Continuando sem as melhorias premium...")
    # Continuar sem as melhorias se houver erro
    result_tracker = None
    kelly_manager = None
    smart_alerts = None
    bet_explainer = None
    

# === Ligas monitoradas ===
LEAGUES_TO_MONITOR = [
    "Premier League", "Bundesliga", "La Liga", "Serie A", "Ligue 1", "MLS",
    "Europa League", "Copa do Brasil", "Campeonato Brasileiro Série A",
    "Campeonato Brasileiro Série B", "Campeonato Argentino (Primeira Divisão)",
    "Liga Profesional Argentina",  # ✅ ID 128 - Liga Argentina Oficial
    "Primeira Liga (Portugal)",  # ✅ ID 94 - Novo campeonato
    "Copa Libertadores da América", "Copa Sul-Americana", "Champions League"
]

# === Variáveis globais ===
games_today = []
sent_bets = set()
analysis_cache = {}
pre_suggestions = {
}  # {match_id: {"timestamp": ..., "picks": [...], "match_name": ...}}
confirmed_fixtures = set()  # IDs dos jogos confirmados para análise final
last_premiums = []
last_combos = []

# Inicialização segura das estatísticas globais do funil
global_funnel_stats = {
    "total_analyzed": 0,
    "phase1_rejections": 0,
    "phase1_passed": 0,
    "phase2_rejections": 0,
    "phase2_passed": 0,
    "phase3_rejections": 0,
    "phase3_passed": 0,
    "approved": 0,
}

# Controle de deduplicação - evita dupla contagem pre + final analysis
analyzed_fixtures_today = set()  # fixture_ids já processados para estatísticas


# =========================
# Sistema de Cache Persistente
# =========================
def state_path_for(date):
    """Retorna o caminho do arquivo de estado para uma data específica"""
    return f"data/state_{date:%Y%m%d}.json"


def file_age_hours(path):
    """Retorna a idade do arquivo em horas"""
    try:
        if not os.path.exists(path):
            return float('inf')
        mtime = os.path.getmtime(path)
        return (time.time() - mtime) / 3600
    except:
        return float('inf')


def load_daily_state():
    """Carrega estado diário do cache. Retorna True se dados válidos foram carregados."""
    global games_today, sent_bets, analysis_cache, pre_suggestions, confirmed_fixtures, last_premiums, last_combos, global_funnel_stats, analyzed_fixtures_today
    try:
        today = now_br().date()
        state_file = state_path_for(today)

        if not os.path.exists(state_file):
            return False

        # Verifica idade do cache - cache com 0 jogos só é válido por 6h
        cache_age = file_age_hours(state_file)

        with open(state_file, 'r', encoding='utf-8') as f:
            state = json.load(f)

        # Carrega dados globais do cache
        games_today = state.get('games_today', [])
        sent_bets = set(state.get('sent_bets', []))
        analysis_cache = state.get('analysis_cache', {})
        # Corrige tipos de chave: JSON salva int como string
        pre_suggestions = {
            k: v for k, v in state.get('pre_suggestions', {}).items()
        } if state.get('pre_suggestions') else {}

        confirmed_fixtures = set(
            int(f) for f in state.get('confirmed_fixtures', []))
        last_premiums = state.get('last_premiums', [])
        last_combos = state.get('last_combos', [])

        # Estatísticas globais do funil (diárias, persistentes)
        global_funnel_stats = state.get(
            'global_funnel_stats', {
                "total_analyzed": 0,
                "phase1_rejections": 0,
                "phase1_passed": 0,
                "phase2_rejections": 0,
                "phase2_passed": 0,
                "phase3_rejections": 0,
                "phase3_passed": 0,
                "approved": 0,
            })

        # Controle de deduplicação (fixture_ids já analisados)
        analyzed_fixtures_today = set(
            int(f) for f in state.get('analyzed_fixtures_today', []))

        # Se tem jogos, cache sempre válido
        if len(games_today) > 0:
            logger.info(
                f"🔄 Cache diário carregado: {len(games_today)} jogos, {len(sent_bets)} apostas enviadas"
            )
            return True

        # Se não tem jogos, sempre buscar novos
        logger.info(f"🔄 Cache vazio - buscando novos jogos")
        return False

    except Exception as e:
        logger.warning(f"⚠️ Erro ao carregar cache diário: {e}")
        return False


def accumulate_analyzer_stats(fixture_id, stats_before):
    """Acumula estatísticas do analyzer nas estatísticas globais diárias (por deltas, com deduplicação, semântica de funil exclusiva)"""
    global global_funnel_stats, analyzed_fixtures_today

    # Evita dupla contagem: só acumula se fixture não foi analisado antes
    if fixture_id not in analyzed_fixtures_today:
        # Calcula deltas desde o último snapshot
        deltas = {}
        for key in analyzer.stats:
            if key in stats_before:
                deltas[key] = analyzer.stats[key] - stats_before[key]

        # Conta fixture como analisado
        global_funnel_stats["total_analyzed"] += 1

        # Semântica de funil com exclusividade por fase
        # Fase 1: fixture PASSA se algum pick passou, senão REJEITADO se algum foi rejeitado
        if deltas.get("phase1_passed", 0) > 0:
            global_funnel_stats["phase1_passed"] += 1
        elif deltas.get("phase1_rejections", 0) > 0:
            global_funnel_stats["phase1_rejections"] += 1

        # Só avalia Fase 2 se passou na Fase 1
        if deltas.get("phase1_passed", 0) > 0:
            if deltas.get("phase2_passed", 0) > 0:
                global_funnel_stats["phase2_passed"] += 1
            elif deltas.get("phase2_rejections", 0) > 0:
                global_funnel_stats["phase2_rejections"] += 1

        # Só avalia Fase 3 se passou na Fase 2
        if deltas.get("phase2_passed", 0) > 0:
            if deltas.get("phase3_passed", 0) > 0:
                global_funnel_stats["phase3_passed"] += 1
                global_funnel_stats["approved"] += 1
            elif deltas.get("phase3_rejections", 0) > 0:
                global_funnel_stats["phase3_rejections"] += 1

        # Marca fixture como já analisado
        analyzed_fixtures_today.add(fixture_id)

    # Reset analyzer stats após acumulação para evitar dupla contagem
    analyzer.stats = {k: 0 for k in analyzer.stats}


def save_daily_state():
    """Salva o estado atual para cache diário"""
    try:
        today = now_br().date()
        state_file = state_path_for(today)
        os.makedirs(os.path.dirname(state_file), exist_ok=True)

        state = {
            'timestamp': now_br().isoformat(),
            'games_today': games_today,
            'sent_bets': list(sent_bets),  # Converte set para lista
            'analysis_cache': analysis_cache,
            'pre_suggestions': pre_suggestions,
            'confirmed_fixtures':
            list(confirmed_fixtures),  # Converte set para lista
            'last_premiums': last_premiums,
            'last_combos': last_combos,
            'global_funnel_stats':
            global_funnel_stats,  # Persiste estatísticas globais do funil
            'analyzed_fixtures_today':
            list(analyzed_fixtures_today)  # Persiste controle de deduplicação
        }

        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.warning(f"⚠️ Erro ao salvar cache diário: {e}")


def league_stats_fresh():
    """Verifica se league_stats.csv está atualizado (menos de 24h)"""
    return file_age_hours("data/league_stats.csv") < 24


def process_league_stats():
    """Processa estatísticas das ligas com verificação de cache de 24h"""
    try:
        # Verifica se league_stats.csv está fresh (menos de 24h)
        if not league_stats_fresh():
            logger.info("📊 Coletando estatísticas das ligas...")
            league_collector.collect_league_stats(
                analyzer.LEAGUE_IDS,
                season=datetime.now().year,
                output="data/league_stats.csv",
                last_n=4)
        else:
            logger.info("✅ Estatísticas das ligas já atualizadas (< 24h)")

        # TEMPORARIAMENTE DESABILITADO - processamento pandas estava travando
        # Sempre atualiza league_stats.json para o dashboard se necessário
        logger.info(
            "⚠️ Processamento league_stats.json temporariamente desabilitado para não travar o bot"
        )

    except Exception as e:
        logger.error(f"⚠️ Erro ao processar estatísticas das ligas: {e}")


# =========================
# Helpers
# =========================
def parse_datetime(date_str):
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except Exception:
        return datetime.now(timezone.utc)


def get_minutes_until(match_date_str):
    try:
        match_dt = parse_datetime(match_date_str)
        now = datetime.now(timezone.utc)
        if match_dt.tzinfo is None:
            match_dt = match_dt.replace(tzinfo=timezone.utc)
        return (match_dt - now).total_seconds() / 60
    except Exception:
        return 999999


def utc_to_brasilia(utc_dt_str):
    try:
        utc_dt = datetime.fromisoformat(utc_dt_str.replace("Z", "+00:00"))
        return utc_to_br(utc_dt).strftime("%d/%m %H:%M")
    except Exception:
        return "Horário inválido"


def translate_market_to_portuguese(market, direction):
    """Traduz mercados técnicos para português brasileiro"""

    # Dicionário de mercados em português
    market_translations = {
        # GOLS
        "goals_total": "Gols Total",
        "goals_1h": "Gols 1T",
        "goals_2h": "Gols 2T",
        "goals_home": "Gols Casa",
        "goals_away": "Gols Fora",

        # ESCANTEIOS
        "corners_total": "Escanteios Total",
        "corners_1h": "Escanteios 1T",
        "corners_2h": "Escanteios 2T",
        "corners_home": "Escanteios Casa",
        "corners_away": "Escanteios Fora",
        "team_corners_total": "Escanteios Total",

        # CARTÕES
        "cards_total": "Cartões Total",
        "cards_1h": "Cartões 1T",
        "cards_2h": "Cartões 2T",
        "cards_home": "Cartões Casa",
        "cards_away": "Cartões Fora",

        # CHUTES
        "shots_total": "Chutes Total",
        "shots_on_target": "Chutes no Gol",
        "shots_home": "Chutes Casa",
        "shots_away": "Chutes Fora",

        # OUTROS
        "btts": "Ambas Marcam",
        "match_winner": "Vencedor",
        "handicap": "Handicap",
        "double_chance": "Chance Dupla",
        "both_halves": "Ambos Tempos",
        "clean_sheet": "Gol Contra Zero"
    }

    # Direções em português
    direction_translations = {
        "over": "MAIS",
        "under": "MENOS",
        "yes": "SIM",
        "no": "NÃO",
        "home": "CASA",
        "away": "FORA",
        "draw": "EMPATE",
        "mais": "MAIS",
        "menos": "MENOS"
    }

    # Traduz mercado
    market_pt = market_translations.get(market,
                                        market.replace('_', ' ').title())

    # Traduz direção
    direction_pt = direction_translations.get(direction.lower(),
                                              direction.upper())

    return f"{market_pt} {direction_pt}"


# =========================
# Fluxo inicial
# =========================
def send_initial_update():
    global games_today
    try:
        init_log()

        # 🔍 Busca jogos diretamente da API (sem cache)
        logger.info("🔍 Buscando jogos do dia...")
        games_today = analyzer.get_upcoming_matches(LEAGUES_TO_MONITOR)

        logger.info(
            f"✅ Send_initial_update concluído - {len(games_today)} jogos carregados"
        )

        # Envia lista de jogos no Telegram
        if games_today and monitor:
            try:
                message = f"🏆 **VAL.Bot PRO 8.3** - Lista de jogos hoje ({len(games_today)} jogos)\n\n"
                for i, match in enumerate(games_today[:10], 1):  # Top 10 jogos
                    kickoff_br = utc_to_brasilia(match['fixture']['date'])
                    message += f"{i}. **{match['home_name']}** x **{match['away_name']}**\n"
                    message += f"   📍 {match['league']['name']} - {kickoff_br}\n\n"

                if len(games_today) > 10:
                    message += f"... e mais {len(games_today) - 10} jogos\n\n"

                message += "🔍 Bot ativo - análises automáticas em breve!"
                monitor.send_telegram_message(message)
                logger.info("📱 Lista de jogos enviada no Telegram")
            except Exception as e:
                logger.warning(f"⚠️ Erro ao enviar lista inicial: {e}")

        # Inicializa logs e coleta estatísticas dos times se necessário
        init_log()
        if games_today:
            collect_team_stats_if_needed()

    except Exception as e:
        logger.error(f"❌ Erro no fluxo inicial: {e}")


# =========================
# Coleta de estatísticas dos times
# =========================
def collect_team_stats_if_needed():
    """Coleta estatísticas dos times se necessário (24h de freshness)"""
    try:
        team_stats_path = "data/team_stats.csv"
        should_collect = False

        if not os.path.exists(team_stats_path) or os.path.getsize(
                team_stats_path) == 0:
            should_collect = True
            logger.info("📊 team_stats.csv vazio - coletando estatísticas")
        else:
            # Verifica idade do arquivo
            file_age = time.time() - os.path.getmtime(team_stats_path)
            if file_age > 24 * 3600:  # 24 horas
                should_collect = True
                logger.info("📊 team_stats.csv antigo (>24h) - atualizando")

        if should_collect and games_today:
            logger.info("🔄 Coletando estatísticas dos times...")
            collector = TeamStatsCollector(analyzer)
            collector.collect_and_save(games_today, team_stats_path)
            logger.info("✅ Estatísticas dos times coletadas")

    except Exception as e:
        logger.warning(f"⚠️ Erro ao coletar estatísticas dos times: {e}")


# =========================
# Ciclo de análise
# =========================
def analyze_and_track():
    global sent_bets, analysis_cache, last_premiums, last_combos
    if not games_today:
        return
    try:
        for match in games_today:
            match_id = match['fixture']['id']
            mins_to_kickoff = get_minutes_until(match['fixture']['date'])
            
            # Log de timing para debug
            if match_id not in sent_bets and match_id not in pre_suggestions:
                logger.debug(f"⏰ {match['home_name']} x {match['away_name']}: {mins_to_kickoff:.1f} min até o jogo")

            # Pré-análise (2h antes) - Gera pré-sugestões detalhadas
            if 100 <= mins_to_kickoff <= 130 and match_id not in pre_suggestions:
                logger.info(
                    f"🔍 Pré-análise: {match['home_name']} x {match['away_name']} ({mins_to_kickoff}min)"
                )
                # Captura snapshot antes da análise
                stats_before = analyzer.stats.copy()
                pre = analyzer.generate_bets_with_new_model([match])
                # Acumula estatísticas SEMPRE (independente do resultado)
                accumulate_analyzer_stats(match_id, stats_before)

                approved_bets = pre.get("approved_bets", [])

                # Cria pré-sugestão detalhada
                if approved_bets:
                    premiums = analyzer.select_premium_picks(approved_bets)
                    picks_summary = [{
                        "team": p.team,
                        "market": p.market,
                        "direction": p.direction,
                        "line": p.line,
                        "score": p.score,
                        "insights": len(p.insights)
                    } for p in premiums[:3]]  # Top 3 picks

                    pre_suggestions[match_id] = {
                        "timestamp": now_br().isoformat(),
                        "match_name":
                        f"{match['home_name']} x {match['away_name']}",
                        "league": match['league']['name'],
                        "match_time":
                        utc_to_brasilia(match['fixture']['date']),
                        "picks_count": len(approved_bets),
                        "premiums_count": len(premiums),
                        "picks": picks_summary,
                        "mins_to_kickoff": mins_to_kickoff
                    }
                    logger.info(
                        f"✅ Pré-sugestão criada: {len(approved_bets)} apostas, {len(premiums)} premium"
                    )

            # Análise final (30–40 min antes)
            if 30 <= mins_to_kickoff <= 40 and match_id not in sent_bets:
                is_confirmed = match_id in confirmed_fixtures

                if is_confirmed:
                    logger.info(
                        f"✅ Análise CONFIRMADA: {match['home_name']} x {match['away_name']}"
                    )
                else:
                    logger.info(
                        f"🎯 Análise final: {match['home_name']} x {match['away_name']} ({mins_to_kickoff}min)"
                    )

                try:
                    # Captura snapshot antes da análise
                    stats_before = analyzer.stats.copy()
                    result = analyzer.generate_bets_with_new_model([match])
                    # Acumula estatísticas SEMPRE (independente do resultado)
                    accumulate_analyzer_stats(match_id, stats_before)

                    approved_bets = result.get("approved_bets", [])

                    # Log detalhado dos resultados da análise
                    stats = result.get("statistics", {})
                    
                    # ✅ v10.0: Logs corretos para Multi-Mercado
                    if result.get("multi_market_analyses"):
                        # Modo Multi-Mercado ativo
                        total_games = stats.get('total_analyzed', 0)
                        total_picks = stats.get('total_picks', len(approved_bets))
                        games_with_multiple = stats.get('games_with_multiple_markets', 0)
                        avg_markets = stats.get('avg_markets_per_game', 0)
                        
                        logger.info(f"📈 MULTI-MERCADO: {total_games} jogos analisados")
                        logger.info(f"📈 MERCADOS: {total_picks} mercados aprovados")
                        logger.info(f"📈 MÚLTIPLOS: {games_with_multiple} jogos com 2+ mercados")
                        logger.info(f"📈 MÉDIA: {avg_markets} mercados/jogo")
                    else:
                        # Modo v9.0 (fallback)
                        logger.info(f"📈 FUNIL: {stats.get('total_analyzed', 0)} analisados")
                        logger.info(f"📈 Fase1: {stats.get('phase1_rejections', 0)} rejeitados, {stats.get('phase1_passed', 0)} passaram")
                        logger.info(f"📈 Fase2: {stats.get('phase2_rejections', 0)} rejeitados, {stats.get('phase2_passed', 0)} passaram")
                        logger.info(f"📈 Fase3: {stats.get('phase3_rejections', 0)} rejeitados, {stats.get('approved', 0)} aprovados")
                    
                    logger.info(f"✅ RESULTADO: {len(approved_bets)} apostas finais aprovadas")

                    if not approved_bets:
                        logger.info(
                            f"❌ Nenhuma aposta aprovada para {match['home_name']} x {match['away_name']}"
                        )
                        continue

                    premiums_objs = analyzer.select_premium_picks(
                        approved_bets)
                    combos = analyzer.generate_combinations_from_premiums(
                        premiums_objs)

                    last_premiums = [{
                        "fixture_id":
                        p.fixture_id,
                        "team":
                        p.team,
                        "market":
                        p.market,
                        "direction":
                        p.direction,
                        "line":
                        p.line,
                        "score":
                        p.score,
                        "home":
                        match["home_name"],
                        "away":
                        match["away_name"],
                        "kickoff":
                        utc_to_brasilia(match['fixture']['date'])
                    } for p in premiums_objs[:3]]

                    last_combos = [{
                        "teams":
                        c["teams"],
                        "legs":
                        c["legs"],
                        "combined_confidence":
                        c["combined_confidence"],
                        "notes":
                        c.get("synergy_notes", []),
                        "reco":
                        c.get("recommendation", ""),
                        "combined_odds":
                        c.get("combined_odds")
                    } for c in combos[:3]]

                    # Log das apostas aprovadas + Validação Pré-Partida + Envio Telegram
                    try:
                        # ✅ Executa validação pré-partida UMA VEZ por jogo (não por aposta)
                        pre_match_bonus = 0
                        pre_match_details = {}
                        if pre_validator:
                            logger.info(
                                f"⚖️ Validando pré-partida: {match['home_name']} x {match['away_name']}"
                            )
                            pre_match_result = pre_validator.validate(match)
                            pre_match_bonus = pre_match_result.get(
                                "total_bonus", 0)
                            pre_match_details = pre_match_result  # guarda para usar na mensagem

                        # ✅ v10.0: DETECTA ANÁLISE MULTI-MERCADO
                        multi_market_analysis = None
                        if result.get("multi_market_analyses"):
                            # Pega análise deste jogo específico
                            multi_market_analysis = next(
                                (a for a in result["multi_market_analyses"] if a.fixture_id == match_id),
                                None
                            )
                        
                        # ✅ v12.0: APLICA REGRAS DE APOSTAS INDIVIDUAIS VS COMBINADAS
                        individual_bets = []
                        combined_bets = []
                        
                        if multi_market_analysis and multi_market_analysis.approved_markets:
                            # Verifica posições dos times para G4 vs Z4
                            # Obtém posições através do contextual analyzer
                            try:
                                home_id = match.get("home_id") or match.get("teams", {}).get("home", {}).get("id")
                                away_id = match.get("away_id") or match.get("teams", {}).get("away", {}).get("id")
                                league_id = match.get("league", {}).get("id")
                                
                                if home_id and away_id and league_id:
                                    home_position, away_position, total_teams = analyzer.contextual_analyzer._get_table_positions(
                                        home_id, away_id, league_id
                                    )
                                    is_g4_vs_z4_match = is_g4_vs_z4(home_position, away_position)
                                else:
                                    is_g4_vs_z4_match = False
                            except Exception as e:
                                logger.warning(f"⚠️ Erro ao obter posições: {e}")
                                is_g4_vs_z4_match = False
                            
                            # ✅ REGRA CORRIGIDA: Apostas individuais APENAS quando:
                            # 1. G4 vs Z4 (time líder vs rebaixamento)
                            # 2. Time muito favorito (diferença significativa de posição)
                            # 3. Mercado total com score muito alto (70+)
                            
                            total_approved = len(multi_market_analysis.approved_markets)
                            
                            # Se tem apenas 1 mercado aprovado, só envia se for G4 vs Z4 ou score muito alto
                            if total_approved == 1:
                                market_score = multi_market_analysis.approved_markets[0]
                                
                                # Verifica se é G4 vs Z4
                                if is_g4_vs_z4_match:
                                    is_valid_individual, model = betting_models.is_individual_bet_valid(
                                        market=market_score.market,
                                        direction=market_score.direction,
                                        line=market_score.line,
                                        score=market_score.score,
                                        is_g4_vs_z4=True
                                    )
                                    if is_valid_individual:
                                        individual_bets.append((market_score, model))
                                        logger.info(f"🎯 G4 vs Z4: Aposta individual válida - {market_score.market} ({market_score.score})")
                                # Verifica se é score muito alto (70+) para mercado total
                                elif market_score.score >= 70 and market_score.market in ["goals_total", "corners_total", "cards_total"]:
                                    is_valid_individual, model = betting_models.is_individual_bet_valid(
                                        market=market_score.market,
                                        direction=market_score.direction,
                                        line=market_score.line,
                                        score=market_score.score,
                                        is_g4_vs_z4=False
                                    )
                                    if is_valid_individual:
                                        individual_bets.append((market_score, model))
                                        logger.info(f"🎯 Score Alto (70+): Aposta individual válida - {market_score.market} ({market_score.score})")
                                else:
                                    # Score baixo ou não é G4 vs Z4 - aguarda mais mercados
                                    logger.info(f"⏳ Aguardando mais mercados: {market_score.market} ({market_score.score}) - não é G4 vs Z4 nem score alto")
                                    continue  # Não envia nada, aguarda próximo ciclo
                            
                            # Se tem 2+ mercados aprovados, envia como combinada
                            elif total_approved >= 2:
                                logger.info(f"🎯 Múltiplos mercados ({total_approved}): Enviando apostas combinadas")
                                combined_bets = multi_market_analysis.approved_markets
                        
                        # ✅ v12.0: SE TEM APOSTAS INDIVIDUAIS VÁLIDAS, ENVIA INDIVIDUAIS
                        if individual_bets:
                            logger.info(
                                f"🎯 v12.0 APOSTAS INDIVIDUAIS: {len(individual_bets)} mercados válidos para {match['home_name']} x {match['away_name']}"
                            )
                            
                            # Envia cada aposta individual
                            for market_score, model in individual_bets:
                                try:
                                    # Converte MarketScore para BetPick
                                    bet_pick = BetPick(
                                        fixture_id=match_id,
                                        team=market_score.team,
                                        market=market_score.market,
                                        direction=market_score.direction,
                                        score=market_score.score,
                                        insights=market_score.insights,
                                        league_id=match.get("league", {}).get("id"),
                                        match=match,
                                        line=market_score.line
                                    )
                                    
                                    # Envia para Telegram
                                    if monitor:
                                        success = monitor.format_and_send_telegram_bet(
                                            bet_pick, match, pre_match_details
                                        )
                                        if success:
                                            logger.info(f"✅ Aposta individual enviada: {market_score.team} - {market_score.market} ({market_score.score}) - {model.description}")
                                        else:
                                            logger.warning(f"⚠️ Falha ao enviar aposta individual: {market_score.team} - {market_score.market}")
                                    
                                    # Registra no CSV
                                    game_data = {
                                        "home_team": match["home_name"],
                                        "away_team": match["away_name"],
                                        "league": match['league']['name'],
                                        "time": utc_to_brasilia(match['fixture']['date'])
                                    }
                                    log_bet_suggestion(
                                        game_data=game_data,
                                        bet_type=f"{market_score.market}_{market_score.direction}_individual",
                                        prediction=market_score.direction,
                                        odds=0.0,
                                        pre_score=0,
                                        final_confidence=market_score.score,
                                        value=1.0
                                    )
                                    
                                except Exception as e:
                                    logger.error(f"❌ Erro ao processar aposta individual: {e}")
                            
                            # Marca como enviado e continua para próximo jogo
                            sent_bets.add(match_id)
                            update_dashboard()
                            continue
                        
                        # ✅ v12.0: SE TEM APOSTAS COMBINADAS, ENVIA COMBINADAS
                        elif combined_bets and len(combined_bets) > 1:
                            logger.info(
                                f"🎯 v12.0 APOSTAS COMBINADAS: {len(combined_bets)} mercados para {match['home_name']} x {match['away_name']}"
                            )
                            
                            message_lines = [
                                "🔥 <b>VAL.Bot v12.0 - APOSTAS COMBINADAS</b> 🔥",
                                f"📌 <b>{match['home_name']} vs {match['away_name']}</b>",
                                f"🏆 {match['league']['name']}",
                                f"⏰ {utc_to_brasilia(match['fixture']['date'])}",
                                "",
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                                f"🎯 <b>MERCADOS APROVADOS: {len(combined_bets)}</b>",
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                                ""
                            ]
                            
                            # Adiciona cada mercado aprovado
                            for idx, market_score in enumerate(combined_bets, 1):
                                market_pt = translate_market_to_portuguese(market_score.market, market_score.direction)
                                
                                # Emoji por classificação
                                emoji = "💎" if market_score.score >= 66 else "⭐" if market_score.score >= 60 else "✅"
                                
                                message_lines.extend([
                                    f"<b>{idx}️⃣ {market_pt.upper()} {market_score.line}</b>",
                                    f"   {emoji} Score: {market_score.score}/100 - {market_score.classification}",
                                    f"   🎯 Time: {market_score.team}",
                                    f"   📊 Top 5: {'✅ Sim' if market_score.top5_status else '⚠️ Não'}",
                                ])
                                
                                # Adiciona insights (top 3)
                                if market_score.insights:
                                    message_lines.append("   💡 Insights:")
                                    for insight in market_score.insights[:3]:
                                        message_lines.append(f"      • {insight}")
                                
                                message_lines.append("")  # Linha em branco
                            
                            # Adiciona estatísticas gerais
                            message_lines.extend([
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                                f"📊 <b>ESTATÍSTICAS DO JOGO:</b>",
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                                f"🔍 Total Analisados: {len(multi_market_analysis.approved_markets) + len(multi_market_analysis.rejected_markets)} mercados",
                                f"✅ Aprovados: {len(combined_bets)}",
                                f"❌ Rejeitados: {len(multi_market_analysis.rejected_markets)}",
                                f"🏆 Melhor Score: {max(m.score for m in combined_bets) if combined_bets else 0}",
                                f"📈 Score Médio: {sum(m.score for m in combined_bets) / len(combined_bets) if combined_bets else 0:.1f}",
                            ])
                            
                            # Adiciona recomendação de stake
                            stakes = []
                            for idx, market_score in enumerate(combined_bets, 1):
                                if market_score.score >= 66:
                                    stake = 1.5 if idx == 1 else 1.0 if idx == 2 else 0.5
                                elif market_score.score >= 60:
                                    stake = 1.2 if idx == 1 else 0.8 if idx == 2 else 0.4
                                else:
                                    stake = 1.0 if idx == 1 else 0.6 if idx == 2 else 0.3
                                stakes.append((idx, stake, market_score.market))
                            
                            total_stake = sum(s[1] for s in stakes)
                            
                            message_lines.extend([
                                "",
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                                f"💰 <b>RECOMENDAÇÃO DE STAKE:</b>",
                                f"━━━━━━━━━━━━━━━━━━━━━━━━━━",
                            ])
                            
                            for idx, stake, market in stakes:
                                emoji = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉"
                                message_lines.append(f"{emoji} Mercado {idx}: {stake}u")
                            
                            message_lines.append(f"")
                            message_lines.append(f"📊 <b>TOTAL INVESTIDO: {total_stake}u neste jogo</b>")
                            
                            message = "\n".join(message_lines)
                            
                            if monitor:
                                monitor.send_telegram_message(message)
                                logger.info(
                                    f"✅ v12.0 Mensagem combinadas enviada: {len(combined_bets)} mercados"
                                )
                            
                            # Registra cada mercado no CSV
                            for market_score in combined_bets:
                                game_data = {
                                    "home_team": match["home_name"],
                                    "away_team": match["away_name"],
                                    "league": match['league']['name'],
                                    "time": utc_to_brasilia(match['fixture']['date'])
                                }
                                log_bet_suggestion(
                                    game_data=game_data,
                                    bet_type=f"{market_score.market}_{market_score.direction}_combined",
                                    prediction=market_score.direction,
                                    odds=0.0,
                                    pre_score=0,
                                    final_confidence=market_score.score,
                                    value=1.0
                                )
                            
                            # Marca como enviado e continua para próximo jogo
                            sent_bets.add(match_id)
                            update_dashboard()
                            continue
                        
                        # ✅ PRIORIZA COMBINADAS (se existirem e tiverem boa confiança)
                        if combos:
                            logger.info(
                                f"🎯 Encontradas {len(combos)} combinadas com sinergia - enviando top 3"
                            )
                            for combo in combos[:3]:
                                legs = combo["legs"]

                                # Formata pernas com linha (handicap) e tradução PT-BR
                                def format_leg(leg):
                                    market_pt = translate_market_to_portuguese(
                                        leg['market'], leg['direction'])
                                    linha = ""
                                    if leg.get('line') is not None:
                                        linha = f" {leg['line']}"
                                    return f"   • {leg['team']} - {market_pt}{linha} - {leg['score']}/100"

                                legs_text = "\n".join(
                                    [format_leg(leg) for leg in legs])

                                synergy_notes = "\n".join(
                                    [f"   💡 {note}"
                                     for note in combo.get("synergy_notes", [])]
                                )

                                # Odds combinadas (se disponíveis)
                                combined_odds = combo.get("combined_odds")
                                if not combined_odds:
                                    try:
                                        o1 = legs[0].get("odds")
                                        o2 = legs[1].get("odds")
                                        if o1 and o2:
                                            combined_odds = round(
                                                float(o1) * float(o2), 2)
                                    except Exception:
                                        combined_odds = None

                                # Stake e Modelo de Entrada (padrões)
                                stake_txt = "1u"
                                modelo_txt = "DUPLA em bilhete único (multiplicador)"

                                message_lines = [
                                    "🔥 <b>VAL.Bot PRO 8.3 - COMBINADA PREMIUM (SINERGIA)</b> 🔥",
                                    f"📌 {legs[0]['match']['home_name']} vs {legs[0]['match']['away_name']}",
                                    f"🏆 {legs[0]['match']['league']['name']}",
                                    f"⏰ {utc_to_brasilia(legs[0]['match']['fixture']['date'])}",
                                    "🎯 Pernas:",
                                    f"{legs_text}",
                                    f"⭐ Confiança Combinada: {combo['combined_confidence']}/100",
                                    "📈 Sinergia Detectada:",
                                    f"{synergy_notes}" if synergy_notes else "   💡 Sinais positivos de correlação entre as pernas",
                                    f"💡 Recomendação: {combo['recommendation']}",
                                    f"🎯 Stake: {stake_txt}",
                                    f"📋 Modelo de Entrada: {modelo_txt}",
                                ]
                                if combined_odds:
                                    message_lines.append(
                                        f"💰 Odds Combinadas: {combined_odds}")

                                message = "\n".join(message_lines)

                                if monitor:
                                    monitor.send_telegram_message(message)
                                    logger.info(
                                        f"✅ Combinada enviada: {combo['combined_confidence']}/100 - {combo['recommendation']}"
                                    )

                                # Registra cada perna da combinada no CSV
                                for leg in legs:
                                    game_data = {
                                        "home_team":
                                        leg["match"]["home_name"],
                                        "away_team":
                                        leg["match"]["away_name"],
                                        "league":
                                        leg["match"]["league"]["name"],
                                        "time":
                                        utc_to_brasilia(
                                            leg["match"]["fixture"]["date"])
                                    }
                                    log_bet_suggestion(
                                        game_data=game_data,
                                        bet_type=
                                        f"{leg['market']}_{leg['direction']}_combo",
                                        prediction=leg['direction'],
                                        odds=float(combined_odds)
                                        if combined_odds else 0.0,
                                        pre_score=0,
                                        final_confidence=combo[
                                            'combined_confidence'],
                                        value=1.0)
                        else:
                            # ❗ Fallback: se NÃO houver combinadas, envia picks individuais
                            logger.info(
                                "ℹ️ Nenhuma combinada premium gerada - enviando picks individuais"
                            )
                            
                            # === v12.1: VERIFICAR ALERTAS ESPECIAIS ANTES DE ENVIAR ===
                            if smart_alerts:
                                try:
                                    special_alerts = smart_alerts.check_special_conditions(match, premiums_objs[:3])
                                    if special_alerts:
                                        logger.info(f"🚨 {len(special_alerts)} alertas especiais detectados!")
                                except Exception as e:
                                    logger.error(f"❌ Erro nos alertas: {e}")
                            
                            for premium in premiums_objs[:3]:
                                original_score = premium.score
                                if pre_match_bonus > 0:
                                    premium.score = min(
                                        100, original_score + pre_match_bonus)
                                    logger.info(
                                        f"📈 Score atualizado: {original_score} → {premium.score} (+{pre_match_bonus} pré-partida)"
                                    )

                                # === v12.1: CALCULAR STAKE COM KELLY CRITERION ===
                                stake_units = 1.0  # Padrão
                                stake_amount = 10.0  # Padrão
                                if kelly_manager:
                                    try:
                                        stake_info = kelly_manager.calculate_optimal_stake(
                                            bet_score=premium.score,
                                            odds=getattr(premium, 'odds', 1.8)
                                        )
                                        stake_units = stake_info['stake_units']
                                        stake_amount = stake_info['stake_amount']
                                        logger.info(f"💰 Kelly Stake: {stake_units:.2f}u (R$ {stake_amount:.2f})")
                                    except Exception as e:
                                        logger.error(f"❌ Erro no Kelly: {e}")

                                game_data = {
                                    "home_team":
                                    match["home_name"],
                                    "away_team":
                                    match["away_name"],
                                    "league":
                                    match['league']['name'],
                                    "time":
                                    utc_to_brasilia(match['fixture']['date'])
                                }
                                log_bet_suggestion(
                                    game_data=game_data,
                                    bet_type=
                                    f"{premium.market}_{premium.direction}",
                                    prediction=premium.direction,
                                    odds=0.0,
                                    pre_score=0,
                                    final_confidence=premium.score,
                                    value=stake_units)

                                # === v12.1: ENVIAR APOSTA NORMAL ===
                                if monitor:
                                    monitor.format_and_send_telegram_bet(
                                        premium, match, pre_match_details)
                                    
                                    # === v12.1: ENVIAR EXPLICAÇÃO DETALHADA ===
                                    if bet_explainer:
                                        try:
                                            explanation = bet_explainer.explain_bet(premium)
                                            explanation_msg = bet_explainer.format_for_telegram(explanation, match)
                                            monitor.send_telegram_message(explanation_msg)
                                            logger.info("📊 Explicação enviada!")
                                        except Exception as e:
                                            logger.error(f"❌ Erro na explicação: {e}")
                                    
                                    # === v12.1: ENVIAR INFO DE STAKE KELLY ===
                                    if kelly_manager:
                                        try:
                                            stake_msg = (
                                                f"💰 <b>GESTÃO DE BANCA (Kelly Criterion)</b>\n\n"
                                                f"Stake recomendado: <b>{stake_units:.2f}u</b> (R$ {stake_amount:.2f})\n"
                                                f"Percentual da banca: {stake_info['stake_pct']}%\n"
                                                f"Probabilidade estimada: {stake_info['probability']}%\n"
                                                f"Valor esperado: R$ {stake_info['expected_value']:.2f}\n\n"
                                                f"💰 Banca atual: R$ {kelly_manager.current_bankroll:.2f}"
                                            )
                                            monitor.send_telegram_message(stake_msg)
                                        except Exception as e:
                                            logger.error(f"❌ Erro no stake msg: {e}")

                    except Exception as log_err:
                        logger.error(
                            f"❌ Erro ao registrar ou validar análise: {log_err}"
                        )

                    sent_bets.add(match_id)
                    update_dashboard()

                except Exception as analysis_error:
                    import traceback
                    logger.error(
                        f"❌ ERRO DETALHADO na análise de {match['home_name']} x {match['away_name']}"
                    )
                    logger.error(f"❌ Tipo: {type(analysis_error).__name__}")
                    logger.error(f"❌ Mensagem: {str(analysis_error)}")
                    logger.error(f"❌ Traceback completo:")
                    for line in traceback.format_exc().split('\n'):
                        if line.strip():
                            logger.error(f"❌   {line}")

        if datetime.now().minute % 30 == 0:
            register_daily_analysis()

    except Exception as e:
        logger.error(f"❌ Erro no ciclo de análise: {e}")


# =========================
# Registro de estatísticas
# =========================
def register_daily_analysis():
    try:
        if not games_today:
            return
        os.makedirs("data", exist_ok=True)
        csv_path = "data/daily_analysis.csv"
        file_exists = os.path.exists(csv_path)

        rows = []
        for match in games_today[:5]:
            # Salva estatísticas atuais para não contaminar as globais
            saved_stats = analyzer.stats.copy()

            res = analyzer.generate_bets_with_new_model([match])

            # Restaura estatísticas (não acumula este run de preview)
            analyzer.stats = saved_stats

            rows.append({
                "date": now_br().isoformat(),
                "game": f"{match['home_name']} x {match['away_name']}",
                "approved_count": len(res.get("approved_bets", [])),
                "approval_rate": f"{res.get('approval_rate', 0):.1f}",
            })

        with open(csv_path, "a", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(
                csvfile,
                fieldnames=["date", "game", "approved_count", "approval_rate"])
            if not file_exists:
                writer.writeheader()
            writer.writerows(rows)

    except Exception as e:
        logger.error(f"❌ Erro ao registrar análise: {e}")


# =========================
# Dashboard v9.0 — Completo com Pré-Sugestões, Pré-Jogo e Fluxo
# =========================
def update_dashboard():
    try:
        # Detecta o diretório correto do dashboard (onde está o main.py)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        dashboard_dir = os.path.join(script_dir, "dashboard")
        os.makedirs(dashboard_dir, exist_ok=True)

        # Garante que data.json existe
        data_path = os.path.join(dashboard_dir, "data.json")
        if not os.path.exists(data_path):
            with open(data_path, "w", encoding="utf-8") as f:
                json.dump({"error": "Initializing..."}, f)

        # --- Dados Gerais ---
        current_time_br = now_br().strftime("%H:%M:%S")
        total_games = len(games_today)
        games_analyzed = len([
            g for g in games_today if g['fixture']['id'] in sent_bets
            or g['fixture']['id'] in pre_suggestions
        ])

        # --- Estatísticas do Funil ---
        funnel = global_funnel_stats

        # --- Pré-Sugestões (2h antes do jogo) - Formato v9.0 ---
        recent_pre_suggestions = []
        for fid, data in list(pre_suggestions.items()):
            match = next((m for m in games_today if m['fixture']['id'] == fid), None)
            if match and data.get("picks"):
                recent_pre_suggestions.append({
                    "match_id": fid,
                    "match": {
                        "home_name": match['home_name'],
                        "away_name": match['away_name'],
                        "league": match['league'],
                        "fixture": match['fixture'],
                        "venue": match.get('venue', {})
                    },
                    "picks": data.get("picks", []),
                    "premiums": data.get("premiums", []),
                    "picks_count": data.get("picks_count", 0),
                    "premiums_count": data.get("premiums_count", 0),
                    "mins_to_kickoff": int(data.get("mins_to_kickoff", 0))
                })

        # --- Apostas Aprovadas (last_5_bets) - Definir ANTES de usar ---
        last_5_bets = []
        for match in games_today[:5]:
            if match['fixture']['id'] in sent_bets:
                last_5_bets.append({
                    "match":
                    f"{match['home_name']} vs {match['away_name']}",
                    "league":
                    match['league']['name'],
                    "time":
                    utc_to_brasilia(match['fixture']['date']),
                    "status":
                    "✅ Aprovada"
                })

        # --- Apostas Aprovadas (finais) - Formato v9.0 ---
        approved_bets_list = []
        for bet_data in last_5_bets:
            if isinstance(bet_data, dict):
                approved_bets_list.append(bet_data)

        # --- Dados de Pré-Jogo (árbitro, clima, odds) ---
        pre_match_data = []
        for match in games_today[:5]:
            fid = match['fixture']['id']
            if fid in pre_suggestions:
                # Simula dados de pré-jogo (você pode armazenar o resultado real do PreMatchValidator)
                pre_match_data.append({
                    "match":
                    f"{match['home_name']} vs {match['away_name']}",
                    "referee":
                    "Raphael Claus" if fid % 2 == 0 else "Wilton Pereira",
                    "weather":
                    "Chuva leve" if fid % 3 == 0 else "Céu limpo",
                    "odds":
                    "2.2",
                    "bonus":
                    3
                })

        # --- Combinadas Premium ---
        recent_combos = last_combos[:3] if 'last_combos' in globals() else []

        # --- Todos os jogos com status ---
        all_games_data = []
        filtered_games = []
        approved_games = []
        
        for g in games_today:
            fid = g['fixture']['id']
            # Verifica se foi aprovado
            if any(bet.get('match', {}).get('fixture', {}).get('id') == fid for bet in approved_bets_list):
                approved_games.append(fid)
            # Adiciona ao array de todos os jogos
            all_games_data.append({
                "fixture": g['fixture'],
                "home_name": g['home_name'],
                "away_name": g['away_name'],
                "league": g['league'],
                "venue": g.get('venue', {})
            })

        # --- Monta JSON Final v9.0 ---
        data = {
            "timestamp":
            now_br().isoformat(),
            "current_time_br":
            current_time_br,
            "bot_version":
            "9.0",
            "bot_running":
            True,
            
            # Estatísticas gerais
            "total_games":
            total_games,
            "total_analyzed":
            funnel.get("total_analyzed", 0),
            "top5_filtered":
            funnel.get("top5_filtered", 0),
            "approval_rate":
            (funnel.get("approved", 0) / funnel.get("total_analyzed", 1) * 100) if funnel.get("total_analyzed", 0) > 0 else 0,
            
            # Dados principais
            "approved_bets":
            approved_bets_list,
            "pre_suggestions":
            recent_pre_suggestions,
            "all_games":
            all_games_data,
            "filtered_games":
            filtered_games,
            "approved_games":
            approved_games,
            
            # Estatísticas do funil v9.0
            "statistics": {
                "total_analyzed": funnel.get("total_analyzed", 0),
                "top5_filtered": funnel.get("top5_filtered", 0),
                "approved": funnel.get("approved", 0),
                # Mantém compatibilidade com v8.3
                "phase1_passed": funnel.get("phase1_passed", 0),
                "phase1_rejections": funnel.get("phase1_rejections", 0),
                "phase2_passed": funnel.get("phase2_passed", 0),
                "phase2_rejections": funnel.get("phase2_rejections", 0),
                "phase3_passed": funnel.get("phase3_passed", 0),
                "phase3_rejections": funnel.get("phase3_rejections", 0)
            },
            
            # Dados legados (compatibilidade)
            "summary": {
                "total_games_collected": total_games,
                "games_analyzed": games_analyzed,
                "bets_approved_today": funnel.get("approved", 0),
                "pre_match_validations": len(pre_suggestions)
            },
            "pre_match_data":
            pre_match_data,
            "recent_bets":
            last_5_bets,
            "premium_combos":
            recent_combos,
            "cache_info": {
                "cached_analyses": len(analysis_cache),
                "sent_bets": len(sent_bets),
                "pre_suggestions_count": len(pre_suggestions),
                "confirmed_fixtures": len(confirmed_fixtures)
            },
            "games_today": [{
                "id":
                g['fixture']['id'],
                "home":
                g["home_name"],
                "away":
                g["away_name"],
                "league":
                g["league"]["name"],
                "time":
                utc_to_brasilia(g['fixture']['date']),
                "status":
                "✅ Analisado"
                if g['fixture']['id'] in sent_bets else "⏳ Pendente"
            } for g in games_today[:10]]
        }

        # Salva no arquivo (usando caminho absoluto)
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        save_daily_state()
        logger.info(f"🖥️ Dashboard v9.0 atualizado com sucesso: {data_path}")

    except Exception as e:
        logger.error(f"[DASHBOARD] Erro ao atualizar: {e}")


# =========================
# Servidor Web
# =========================
def start_web_server():

    class Handler(BaseHTTPRequestHandler):

        def log_message(self, format, *args):
            pass

        def do_GET(self):
            try:
                # API endpoints
                if self.path == "/api/pre_suggestions":
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.end_headers()
                    response = {"pre_suggestions": pre_suggestions}
                    self.wfile.write(
                        json.dumps(response,
                                   ensure_ascii=False).encode('utf-8'))
                    return

                # ✅ Endpoint para dashboard em tempo real
                elif self.path == "/api/data":
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.end_headers()
                    try:
                        # Usa caminho absoluto
                        script_dir = os.path.dirname(os.path.abspath(__file__))
                        data_path = os.path.join(script_dir, "dashboard", "data.json")
                        with open(data_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        self.wfile.write(content.encode('utf-8'))
                    except Exception as e:
                        logger.error(f"Erro ao ler dashboard/data.json: {e}")
                        empty_data = {"error": "Dashboard data not available"}
                        self.wfile.write(
                            json.dumps(empty_data).encode('utf-8'))
                    return

                # Arquivos estáticos
                filepath = "dashboard" + self.path
                if filepath == "dashboard/":
                    filepath = "dashboard/index.html"
                if os.path.exists(filepath) and os.path.isfile(filepath):
                    self.send_response(200)
                    if filepath.endswith(".css"):
                        self.send_header("Content-type", "text/css")
                    elif filepath.endswith(".js"):
                        self.send_header("Content-type",
                                         "application/javascript")
                    elif filepath.endswith(".json"):
                        self.send_header("Content-type", "application/json")
                    else:
                        self.send_header("Content-type", "text/html")
                    self.end_headers()
                    with open(filepath, "rb") as f:
                        self.wfile.write(f.read())
                else:
                    self.send_response(404)
                    self.end_headers()
                    self.wfile.write(b"404 Not Found")
            except Exception as e:
                logger.error(f"Erro no servidor web: {e}")

        def do_POST(self):
            try:
                if self.path == "/api/confirm":
                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    data = json.loads(post_data.decode('utf-8'))

                    fixture_id = data.get('fixture_id')
                    if fixture_id:
                        confirmed_fixtures.add(int(fixture_id))
                        save_daily_state()  # Persiste confirmação
                        logger.info(f"✅ Jogo confirmado: {fixture_id}")

                        self.send_response(200)
                        self.send_header("Content-type", "application/json")
                        self.end_headers()
                        response = {
                            "success": True,
                            "message": f"Jogo {fixture_id} confirmado"
                        }
                        self.wfile.write(json.dumps(response).encode('utf-8'))
                    else:
                        self.send_response(400)
                        self.end_headers()
                        self.wfile.write(b"Missing fixture_id")
                else:
                    self.send_response(404)
                    self.end_headers()
                    self.wfile.write(b"404 Not Found")
            except Exception as e:
                logger.error(f"Erro no POST: {e}")
                self.send_response(500)
                self.end_headers()
                self.wfile.write(b"Internal Server Error")

    def run():
        try:
            # Código com retry automático para múltiplas portas
            port_found = False
            for port in [5000, 3000, 8000, 4000]:
                try:
                    server = HTTPServer(("0.0.0.0", port), Handler)
                    logger.info(
                        f"🌍 Servidor web iniciado em http://0.0.0.0:{port}")
                    port_found = True
                    break
                except OSError as e:
                    logger.warning(
                        f"⚠️ Porta {port} ocupada, tentando próxima...")
                    continue

            if not port_found:
                logger.error("❌ Nenhuma porta disponível para o servidor web")
                return
            server.serve_forever()
        except Exception as e:
            logger.error(f"❌ Erro ao iniciar servidor web: {e}")

    Thread(target=run, daemon=True).start()


# =========================
# Manutenção Diária v12.1
# =========================
def daily_maintenance():
    """Executa tarefas diárias de manutenção - v12.1 Premium"""
    global result_tracker, kelly_manager, smart_alerts
    
    logger.info("=" * 60)
    logger.info("🔄 EXECUTANDO MANUTENÇÃO DIÁRIA v12.1")
    logger.info("=" * 60)
    
    # 1. Verificar resultados de apostas pendentes
    if result_tracker:
        try:
            logger.info("📊 Verificando resultados de apostas...")
            results, accuracy = check_results_daily(FOOTBALL_API_KEY)
            
            logger.info(f"✅ Resultados verificados:")
            logger.info(f"   📊 Acertividade real (30 dias): {accuracy['accuracy']}%")
            logger.info(f"   💰 ROI real (30 dias): {accuracy['roi']}%")
            logger.info(f"   🎯 Total: {accuracy['won']} ganhas, {accuracy['lost']} perdidas")
            
            # Enviar relatório no Telegram
            if monitor and accuracy['total_bets'] > 0:
                message = (
                    "📊 <b>RELATÓRIO DIÁRIO v12.1</b>\n\n"
                    f"✅ <b>Acertividade (30 dias):</b> {accuracy['accuracy']}%\n"
                    f"💰 <b>ROI (30 dias):</b> {accuracy['roi']}%\n"
                    f"🎯 <b>Total de apostas:</b> {accuracy['total_bets']}\n"
                    f"   ✅ Ganhas: {accuracy['won']}\n"
                    f"   ❌ Perdidas: {accuracy['lost']}\n\n"
                    f"📈 <b>Sistema v12.1 Premium Ativo</b>"
                )
                monitor.send_telegram_message(message)
        except Exception as e:
            logger.error(f"❌ Erro no tracking de resultados: {e}")
    
    # 2. Salvar estado da banca e verificar condições
    if kelly_manager:
        try:
            kelly_manager.save_state()
            stats = kelly_manager.get_statistics()
            
            logger.info(f"💰 Estado da Banca:")
            logger.info(f"   Banca atual: R$ {stats['current_bankroll']:.2f}")
            logger.info(f"   Mudança: {stats['bankroll_change_pct']:+.2f}%")
            logger.info(f"   ROI: {stats['roi']:.2f}%")
            
            # Verificar se deve pausar apostas
            should_pause, reason = kelly_manager.should_pause_betting()
            if should_pause:
                logger.warning(f"⚠️ {reason}")
                if monitor:
                    monitor.send_telegram_message(f"⚠️ <b>ALERTA KELLY</b>\n\n{reason}")
        except Exception as e:
            logger.error(f"❌ Erro no Kelly Manager: {e}")
    
    # 3. Verificar alertas de streaks e banca
    if smart_alerts and kelly_manager:
        try:
            # Calcular streaks das últimas apostas
            consecutive_wins = 0
            consecutive_losses = 0
            
            for entry in reversed(kelly_manager.history[-10:]):
                if entry['result'] == 'WON':
                    if consecutive_losses == 0:
                        consecutive_wins += 1
                    else:
                        break
                else:
                    if consecutive_wins == 0:
                        consecutive_losses += 1
                    else:
                        break
            
            # Enviar alertas se necessário
            smart_alerts.check_streak_alert(consecutive_wins, consecutive_losses)
            smart_alerts.check_bankroll_alert(
                kelly_manager.current_bankroll,
                kelly_manager.initial_bankroll
            )
        except Exception as e:
            logger.error(f"❌ Erro nos alertas inteligentes: {e}")
    
    logger.info("✅ Manutenção diária concluída!")
    logger.info("=" * 60)


# =========================
# Main loop
# =========================
def main():
    logger.info("=" * 60)
    logger.info(
        "VAL.Bot PRO 8.3 - Fluxo com 2 chamadas API (Picks Premium + Combinadas + LeagueStats)"
    )
    logger.info("=" * 60)

    start_web_server()
    send_initial_update()

    last_report_sent = None
    last_maintenance_date = None  # v12.1: Controle de manutenção diária
    today = now_br().date()

    while True:
        try:
            logger.info("🔄 Executando ciclo de análise...")
            current_time_utc = datetime.now()  # Para cálculos de timing
            current_time_br = now_br()
            current_date_br = current_time_br.date()
            logger.info(
                f"⏰ Hora atual (Brasil): {current_time_br.strftime('%H:%M:%S')}"
            )

            # v12.1: Executar manutenção diária (uma vez por dia às 23h)
            if current_time_br.hour == 23 and current_time_br.minute < 5 and current_date_br != last_maintenance_date:
                try:
                    daily_maintenance()
                    last_maintenance_date = current_date_br
                except Exception as e:
                    logger.error(f"❌ Erro na manutenção diária: {e}")

            if current_time_br.hour == 23 and current_time_br.minute < 5 and current_date_br != last_report_sent:
                try:
                    report = generate_daily_report()
                    if monitor:
                        monitor.send_telegram_message(report)
                except Exception as e:
                    logger.error(f"Erro no relatório: {e}")
                last_report_sent = current_date_br

            if current_date_br != today:
                logger.info("🔄 Novo dia (Brasil) - resetando variáveis")
                today = current_date_br
                last_report_sent = None
                sent_bets.clear()
                analysis_cache.clear()
                pre_suggestions.clear()
                confirmed_fixtures.clear()
                games_today.clear()
                last_premiums.clear()
                last_combos.clear()
                if hasattr(analyzer, "stats"):
                    analyzer.stats = {
                        "total_analyzed": 0,
                        "phase1_rejections": 0,
                        "phase2_rejections": 0,
                        "phase3_rejections": 0,
                        "approved": 0
                    }
                # Reset e busca jogos novos
                games_today.clear()
                send_initial_update()

            logger.info("📊 Iniciando análise de jogos...")
            analyze_and_track()
            logger.info("🖥️ Atualizando dashboard...")
            update_dashboard()
            logger.info("✅ Ciclo completo - aguardando 5 minutos...")

        except KeyboardInterrupt:
            logger.info("⛔ Interrompido pelo usuário")
            break
        except Exception as e:
            logger.error(f"❌ Erro no ciclo principal: {e}")

        time.sleep(120)  # 2 minutos - permite capturar pré-análise e análise final corretamente


# =========================
# Função para enviar aposta para Telegram (com linha/handicap e detalhes pré-partida)
# =========================
def format_and_send_telegram_bet(self, premium, match, pre_match_details=None):
    """Formata e envia uma aposta aprovada para o Telegram (com detalhes pré-partida)"""
    if not self.bot_token or not self.chat_id:
        logger.warning("⚠️ Telegram não configurado - pulando envio")
        return False

    try:
        home = match["home_name"]
        away = match["away_name"]
        league = match["league"]["name"]
        kickoff = utc_to_brasilia(match['fixture']['date'])
        team = premium.team
        # Tradução do mercado + direção para PT-BR e inclusão da linha (handicap)
        market_pt = translate_market_to_portuguese(premium.market,
                                                   premium.direction)
        linha_txt = f" {premium.line}" if getattr(premium, "line", None) is not None else ""
        direction_pt = premium.direction.upper()
        score = premium.score

        message = f"""
🔥 <b>VAL.Bot PRO 8.3 - APOSTA APROVADA</b> 🔥
📌 <b>{home} vs {away}</b>
🏆 {league}
⏰ {kickoff}
🎯 {team} - {market_pt}{linha_txt}
⭐ Confiança: {score}/100
        """.strip()

        # ✅ Adiciona detalhes do pré-jogo se disponíveis
        if pre_match_details:
            details = []
            if pre_match_details.get('weather'):
                details.append(f"🌦️ Clima: {pre_match_details['weather']}")
            if pre_match_details.get('referee'):
                details.append(f"📋 Árbitro: {pre_match_details['referee']}")
            if pre_match_details.get('odds'):
                details.append(f"💰 Odds: {pre_match_details['odds']}")
            if details:
                message += "\n\n" + "\n".join(details)

        self.send_telegram_message(message)
        logger.info(
            f"✅ Aposta enviada para Telegram: {team} - {market_pt}{linha_txt}")
        return True
    except Exception as e:
        logger.error(f"❌ Falha ao enviar aposta para Telegram: {e}")
        return False


# Injeta a função na classe ResultMonitor (se ela existir)
if monitor and not hasattr(monitor, 'format_and_send_telegram_bet'):
    import types
    monitor.format_and_send_telegram_bet = types.MethodType(
        format_and_send_telegram_bet, monitor)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")
        raise
