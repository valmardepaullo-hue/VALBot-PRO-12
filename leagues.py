# VALBot PRO v12.0 - Configuração de Ligas
"""
Configuração das ligas suportadas pelo VALBot PRO v12.0
Inclui perfis específicos para normalização e análise
"""

from typing import Dict, Any

# Configuração das ligas suportadas
LEAGUES_CONFIG = {
    # Ligas Nacionais Principais
    "Premier League": {
        "id": 39,
        "name": "Premier League",
        "country": "England",
        "season": 2024,
        "pace_multiplier": 1.2,
        "intensity_multiplier": 1.1,
        "normalization_factor": 1.0,
        "goals_avg": 2.8,
        "corners_avg": 10.5,
        "cards_avg": 3.2,
        "style": "fast_paced",
        "description": "Liga mais rápida e intensa do mundo"
    },
    
    "Serie A": {
        "id": 135,
        "name": "Serie A",
        "country": "Italy",
        "season": 2024,
        "pace_multiplier": 0.9,
        "intensity_multiplier": 1.0,
        "normalization_factor": 0.95,
        "goals_avg": 2.6,
        "corners_avg": 9.8,
        "cards_avg": 3.8,
        "style": "tactical",
        "description": "Liga tática e defensiva"
    },
    
    "La Liga": {
        "id": 140,
        "name": "La Liga",
        "country": "Spain",
        "season": 2024,
        "pace_multiplier": 1.0,
        "intensity_multiplier": 0.95,
        "normalization_factor": 0.98,
        "goals_avg": 2.7,
        "corners_avg": 10.2,
        "cards_avg": 3.5,
        "style": "possession_based",
        "description": "Liga baseada em posse de bola"
    },
    
    "Bundesliga": {
        "id": 78,
        "name": "Bundesliga",
        "country": "Germany",
        "season": 2024,
        "pace_multiplier": 1.15,
        "intensity_multiplier": 1.05,
        "normalization_factor": 1.02,
        "goals_avg": 2.9,
        "corners_avg": 10.8,
        "cards_avg": 3.1,
        "style": "high_intensity",
        "description": "Liga de alta intensidade e velocidade"
    },
    
    "Ligue 1": {
        "id": 61,
        "name": "Ligue 1",
        "country": "France",
        "season": 2024,
        "pace_multiplier": 1.05,
        "intensity_multiplier": 1.0,
        "normalization_factor": 0.97,
        "goals_avg": 2.6,
        "corners_avg": 9.9,
        "cards_avg": 3.6,
        "style": "balanced",
        "description": "Liga equilibrada entre técnica e física"
    },
    
    # Ligas Brasileiras
    "Brasileirão": {
        "id": 71,
        "name": "Brasileirão",
        "country": "Brazil",
        "season": 2024,
        "pace_multiplier": 1.1,
        "intensity_multiplier": 1.08,
        "normalization_factor": 1.05,
        "goals_avg": 2.7,
        "corners_avg": 10.3,
        "cards_avg": 4.2,
        "style": "physical_intense",
        "description": "Liga brasileira com alta intensidade física"
    },
    
    # Competições Europeias
    "UEFA Champions League": {
        "id": 2,
        "name": "UEFA Champions League",
        "country": "Europe",
        "season": 2024,
        "pace_multiplier": 1.3,
        "intensity_multiplier": 1.2,
        "normalization_factor": 1.1,
        "goals_avg": 2.9,
        "corners_avg": 11.2,
        "cards_avg": 3.0,
        "style": "elite_level",
        "description": "Competição de elite com máxima intensidade"
    },
    
    "UEFA Europa League": {
        "id": 3,
        "name": "UEFA Europa League",
        "country": "Europe",
        "season": 2024,
        "pace_multiplier": 1.15,
        "intensity_multiplier": 1.1,
        "normalization_factor": 1.05,
        "goals_avg": 2.8,
        "corners_avg": 10.8,
        "cards_avg": 3.2,
        "style": "competitive",
        "description": "Segunda competição europeia mais importante"
    },
    
    "Eliminatórias da Copa do Mundo - Europa": {
        "id": 32,
        "name": "Eliminatórias da Copa do Mundo - Europa",
        "country": "Europe",
        "season": 2024,
        "phase": "qualification",
        "pace_multiplier": 1.2,
        "intensity_multiplier": 1.1,
        "normalization_factor": 1.05,
        "goals_avg": 2.7,
        "corners_avg": 10.5,
        "cards_avg": 3.3,
        "style": "international_intense",
        "description": "Eliminatórias europeias para Copa do Mundo - alta intensidade",
        "special_rules": {
            "home_advantage_factor": 1.15,
            "pressure_factor": 1.2,
            "motivation_factor": 1.25
        }
    },
    
    "UEFA Conference League": {
        "id": 848,
        "name": "UEFA Conference League",
        "country": "Europe",
        "season": 2024,
        "pace_multiplier": 1.05,
        "intensity_multiplier": 1.0,
        "normalization_factor": 0.98,
        "goals_avg": 2.6,
        "corners_avg": 10.0,
        "cards_avg": 3.4,
        "style": "emerging",
        "description": "Terceira competição europeia"
    },
    
    # Outras Ligas Importantes
    "Eredivisie": {
        "id": 88,
        "name": "Eredivisie",
        "country": "Netherlands",
        "season": 2024,
        "pace_multiplier": 1.1,
        "intensity_multiplier": 1.05,
        "normalization_factor": 1.0,
        "goals_avg": 2.8,
        "corners_avg": 10.5,
        "cards_avg": 3.0,
        "style": "attacking",
        "description": "Liga holandesa com foco no ataque"
    },
    
    "Primeira Liga": {
        "id": 94,
        "name": "Primeira Liga",
        "country": "Portugal",
        "season": 2024,
        "pace_multiplier": 1.0,
        "intensity_multiplier": 0.95,
        "normalization_factor": 0.92,
        "goals_avg": 2.5,
        "corners_avg": 9.5,
        "cards_avg": 3.7,
        "style": "technical",
        "description": "Liga portuguesa com foco técnico"
    },
    
    "Liga MX": {
        "id": 262,
        "name": "Liga MX",
        "country": "Mexico",
        "season": 2024,
        "pace_multiplier": 1.05,
        "intensity_multiplier": 1.0,
        "normalization_factor": 0.95,
        "goals_avg": 2.6,
        "corners_avg": 9.8,
        "cards_avg": 3.8,
        "style": "balanced",
        "description": "Liga mexicana equilibrada"
    }
}

# Função para obter configuração de uma liga
def get_league_config(league_name: str) -> Dict[str, Any]:
    """
    Retorna a configuração de uma liga específica.
    
    Args:
        league_name: Nome da liga
        
    Returns:
        Dict com configuração da liga ou configuração padrão
    """
    return LEAGUES_CONFIG.get(league_name, {
        "id": 0,
        "name": league_name,
        "country": "Unknown",
        "season": 2024,
        "pace_multiplier": 1.0,
        "intensity_multiplier": 1.0,
        "normalization_factor": 1.0,
        "goals_avg": 2.5,
        "corners_avg": 10.0,
        "cards_avg": 3.5,
        "style": "default",
        "description": "Liga não configurada"
    })

# Função para obter todas as ligas
def get_all_leagues() -> Dict[str, Dict[str, Any]]:
    """
    Retorna todas as ligas configuradas.
    
    Returns:
        Dict com todas as ligas
    """
    return LEAGUES_CONFIG

# Função para obter ligas por país
def get_leagues_by_country(country: str) -> Dict[str, Dict[str, Any]]:
    """
    Retorna ligas de um país específico.
    
    Args:
        country: Nome do país
        
    Returns:
        Dict com ligas do país
    """
    return {name: config for name, config in LEAGUES_CONFIG.items() 
            if config.get("country", "").lower() == country.lower()}

# Função para obter ligas por estilo
def get_leagues_by_style(style: str) -> Dict[str, Dict[str, Any]]:
    """
    Retorna ligas de um estilo específico.
    
    Args:
        style: Estilo da liga
        
    Returns:
        Dict com ligas do estilo
    """
    return {name: config for name, config in LEAGUES_CONFIG.items() 
            if config.get("style", "").lower() == style.lower()}

# Configurações especiais para eliminatórias
KNOCKOUT_PHASE_CONFIG = {
    "extra_time_multiplier": 1.1,
    "penalty_multiplier": 1.05,
    "away_goals_multiplier": 1.02,
    "home_advantage_reduction": 0.95,
    "pressure_multiplier": 1.15,
    "motivation_multiplier": 1.2
}

# Configurações por fase da temporada
SEASON_PHASE_CONFIG = {
    "inicio": {
        "motivation_multiplier": 1.1,
        "fitness_multiplier": 0.95,
        "pressure_multiplier": 0.9
    },
    "meio": {
        "motivation_multiplier": 1.0,
        "fitness_multiplier": 1.0,
        "pressure_multiplier": 1.0
    },
    "final": {
        "motivation_multiplier": 1.2,
        "fitness_multiplier": 0.9,
        "pressure_multiplier": 1.3
    }
}

if __name__ == "__main__":
    # Teste das funções
    print("=== TESTE DE CONFIGURAÇÃO DE LIGAS ===")
    print(f"Total de ligas configuradas: {len(LEAGUES_CONFIG)}")
    print("\nLigas disponíveis:")
    for name, config in LEAGUES_CONFIG.items():
        print(f"- {name} ({config['country']}) - ID: {config['id']}")
    
    print("\n=== TESTE DE FUNÇÕES ===")
    premier_config = get_league_config("Premier League")
    print(f"Premier League: {premier_config['description']}")
    
    european_leagues = get_leagues_by_country("Europe")
    print(f"Ligas europeias: {len(european_leagues)}")
    
    fast_leagues = get_leagues_by_style("fast_paced")
    print(f"Ligas rápidas: {len(fast_leagues)}")
