#!/usr/bin/env python3
"""
Script de verificação completa do VALBot PRO v12.0
Verifica se todos os módulos estão carregados e funcionando
"""

import sys
import os
sys.path.insert(0, '.')

def verificar_sistema():
    print("🔍 VERIFICAÇÃO COMPLETA DO VALBot PRO v12.0")
    print("=" * 60)
    
    try:
        from modules.betting.betting_analyzer import BettingAnalyzer
        
        # Criar instância do analyzer
        analyzer = BettingAnalyzer(football_api_key='test_key')
        
        print("\n📊 STATUS DOS MÓDULOS:")
        print("-" * 40)
        
        # Verificar módulos v11.0
        print(f"✅ V11.0 - H2H Analyzer: {analyzer.h2h_analyzer is not None}")
        
        # Verificar módulos v11.1
        print(f"✅ V11.1 - Contextual Analyzer: {analyzer.contextual_analyzer is not None}")
        
        # Verificar módulos v12.0
        print(f"✅ V12.0 F1 - Liga Normalizer: {hasattr(analyzer, 'liga_normalizer') and analyzer.liga_normalizer is not None}")
        print(f"✅ V12.0 F2 - Adaptive Learning: {hasattr(analyzer, 'adaptive_learning') and analyzer.adaptive_learning is not None}")
        print(f"✅ V12.0 F3 - Advanced Metrics: {hasattr(analyzer, 'advanced_metrics') and analyzer.advanced_metrics is not None}")
        print(f"✅ V12.0 F4 - Multi Dimensional: {hasattr(analyzer, 'multi_dimensional_confluence') and analyzer.multi_dimensional_confluence is not None}")
        print(f"✅ V12.0 F5 - Smart Value: {hasattr(analyzer, 'smart_value_detection') and analyzer.smart_value_detection is not None}")
        print(f"✅ V12.0 F6 - Advanced ML: {hasattr(analyzer, 'advanced_ml') and analyzer.advanced_ml is not None}")
        
        print("\n🎯 TESTE DE ANÁLISE CONTEXTUAL:")
        print("-" * 40)
        
        # Testar análise contextual
        if analyzer.contextual_analyzer:
            print("✅ Módulo contextual carregado")
            
            # Dados de teste
            match_info = {
                "home_id": 1,
                "away_id": 2,
                "league": {"id": 71},
                "home_position": 2,  # Goiás 2º lugar
                "away_position": 15,  # Athletic Club 15º lugar
                "home_name": "Goiás",
                "away_name": "Athletic Club"
            }
            
            try:
                # Testar análise contextual
                factors = analyzer.contextual_analyzer.analyze_contextual_factors(match_info)
                print(f"✅ Análise contextual funcionando")
                print(f"   - Home Position: {factors.home_position}")
                print(f"   - Away Position: {factors.away_position}")
                print(f"   - Home Motivation: {factors.home_motivation}")
                print(f"   - Away Motivation: {factors.away_motivation}")
                
                # Testar cálculo de bônus
                bonus_result = analyzer.contextual_analyzer.calculate_contextual_bonus(factors, "goals_total")
                print(f"✅ Cálculo de bônus funcionando")
                print(f"   - Total Bonus: {bonus_result.get('total_bonus', 0)}")
                print(f"   - Insights: {len(bonus_result.get('insights', []))}")
                
            except Exception as e:
                print(f"❌ Erro na análise contextual: {e}")
        else:
            print("❌ Módulo contextual NÃO carregado")
        
        print("\n🔧 TESTE DE ANÁLISE COMPLETA:")
        print("-" * 40)
        
        # Testar análise completa
        try:
            result = analyzer.analyze_market_v3(
                team_id=1,
                is_home=True,
                market="goals_total",
                direction="mais",
                match_info=match_info
            )
            
            print(f"✅ Análise completa funcionando")
            print(f"   - Status: {result.get('status')}")
            print(f"   - Score: {result.get('score')}")
            print(f"   - Insights: {len(result.get('insights', []))}")
            
            # Verificar se insights contextuais estão presentes
            insights = result.get('insights', [])
            contextual_insights = [i for i in insights if '[CONTEXTO]' in i]
            
            if contextual_insights:
                print(f"✅ Insights contextuais presentes: {len(contextual_insights)}")
                for insight in contextual_insights:
                    print(f"   - {insight}")
            else:
                print("❌ Insights contextuais NÃO presentes")
                
        except Exception as e:
            print(f"❌ Erro na análise completa: {e}")
        
        print("\n📋 RESUMO DA VERIFICAÇÃO:")
        print("-" * 40)
        
        # Contar módulos ativos
        modulos_ativos = 0
        total_modulos = 7
        
        if analyzer.h2h_analyzer: modulos_ativos += 1
        if analyzer.contextual_analyzer: modulos_ativos += 1
        if hasattr(analyzer, 'liga_normalizer') and analyzer.liga_normalizer: modulos_ativos += 1
        if hasattr(analyzer, 'adaptive_learning') and analyzer.adaptive_learning: modulos_ativos += 1
        if hasattr(analyzer, 'advanced_metrics') and analyzer.advanced_metrics: modulos_ativos += 1
        if hasattr(analyzer, 'multi_dimensional_confluence') and analyzer.multi_dimensional_confluence: modulos_ativos += 1
        if hasattr(analyzer, 'smart_value_detection') and analyzer.smart_value_detection: modulos_ativos += 1
        if hasattr(analyzer, 'advanced_ml') and analyzer.advanced_ml: modulos_ativos += 1
        
        print(f"📊 Módulos Ativos: {modulos_ativos}/{total_modulos}")
        
        if modulos_ativos == total_modulos:
            print("🎉 SISTEMA 100% FUNCIONAL!")
        elif modulos_ativos >= 5:
            print("⚠️ SISTEMA PARCIALMENTE FUNCIONAL")
        else:
            print("❌ SISTEMA COM PROBLEMAS")
            
    except Exception as e:
        print(f"❌ ERRO CRÍTICO: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verificar_sistema()




