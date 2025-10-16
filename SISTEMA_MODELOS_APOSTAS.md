# 📋 SISTEMA DE MODELOS DE APOSTAS - DOCUMENTAÇÃO

## 🎯 **REGRAS IMPLEMENTADAS**

### **✅ Apostas Individuais de Equipe**

#### **Escanteios por Tempo (Equipe Individual)**
- **Escanteios 1T MAIS 0.5** - Score mínimo: 45
- **Escanteios 2T MAIS 0.5** - Score mínimo: 45

#### **Cartões (Equipe Individual)**
- **Cartões MAIS 0.5** - Score mínimo: 45
- **Cartões MAIS 1.5** - Score mínimo: 50

#### **Gols (Equipe Individual)**
- **Gols MAIS 0.5** - Score mínimo: 50
- **Gols MAIS 1.5** - Score mínimo: 55

---

### **✅ Mercados Totais (Ambos os Times)**

#### **Escanteios Totais**
- **Escanteios Total MAIS 8.5** - Score mínimo: 50
- **Escanteios Total MAIS 9.5** - Score mínimo: 55

#### **Gols Totais**
- **Gols Total MAIS 1.5** - Score mínimo: 50
- **Gols Total MAIS 2.5** - Score mínimo: 55

#### **Cartões Totais**
- **Cartões Total MAIS 3.5** - Score mínimo: 45
- **Cartões Total MAIS 4.5** - Score mínimo: 50

---

### **✅ Margem Extra (G4 vs Z4)**

#### **Escanteios por Tempo (G4 vs Z4)**
- **Escanteios 1T MAIS 1.5** - Score mínimo: 40
- **Escanteios 2T MAIS 1.5** - Score mínimo: 40
- **Escanteios 1T MAIS 2.5** - Score mínimo: 45
- **Escanteios 2T MAIS 2.5** - Score mínimo: 45

#### **Gols (G4 vs Z4)**
- **Gols MAIS 1.5** - Score mínimo: 45
- **Gols MAIS 2.5** - Score mínimo: 50

---

## 🔍 **COMO USAR O SISTEMA**

### **1. Verificar se é G4 vs Z4**
```python
# Verificar se é G4 vs Z4 (4 primeiros vs 4 últimos)
is_g4_vs_z4 = check_g4_vs_z4(home_position, away_position)
```

### **2. Verificar se aposta individual é válida**
```python
from models.betting_models import betting_models

# Verificar se aposta individual é válida
is_valid, model = betting_models.is_individual_bet_valid(
    market="corners_1h",
    direction="mais",
    line=0.5,
    score=47,
    is_g4_vs_z4=False
)

if is_valid:
    print(f"Aposta individual válida: {model.description}")
else:
    print("Enviar aposta combinada")
```

### **3. Obter descrição do modelo**
```python
description = betting_models.get_model_description(
    market="goals_total",
    direction="mais",
    line=1.5,
    is_g4_vs_z4=False
)
print(description)  # "Gols Total MAIS 1.5 (ambos times)"
```

---

## 📊 **EXEMPLOS DE USO**

### **Exemplo 1: Escanteios 1T Individual**
```python
# Mercado: corners_1h, Direction: mais, Line: 0.5, Score: 47
is_valid, model = betting_models.is_individual_bet_valid(
    market="corners_1h",
    direction="mais", 
    line=0.5,
    score=47,
    is_g4_vs_z4=False
)
# Resultado: True, "Escanteios 1T MAIS 0.5 (equipe individual)"
```

### **Exemplo 2: Gols Total**
```python
# Mercado: goals_total, Direction: mais, Line: 1.5, Score: 52
is_valid, model = betting_models.is_individual_bet_valid(
    market="goals_total",
    direction="mais",
    line=1.5,
    score=52,
    is_g4_vs_z4=False
)
# Resultado: True, "Gols Total MAIS 1.5 (ambos times)"
```

### **Exemplo 3: G4 vs Z4**
```python
# Mercado: corners_1h, Direction: mais, Line: 1.5, Score: 42, G4 vs Z4
is_valid, model = betting_models.is_individual_bet_valid(
    market="corners_1h",
    direction="mais",
    line=1.5,
    score=42,
    is_g4_vs_z4=True
)
# Resultado: True, "Escanteios 1T MAIS 1.5 (G4 vs Z4)"
```

---

## 🎯 **INTEGRAÇÃO COM O BOT**

### **Fluxo de Decisão**
1. **Analisar mercado aprovado**
2. **Verificar se é G4 vs Z4**
3. **Verificar se aposta individual é válida**
4. **Se válida**: Enviar aposta individual
5. **Se não válida**: Enviar aposta combinada

### **Código de Integração**
```python
def decide_bet_type(market_score, home_position, away_position):
    """Decide se deve enviar aposta individual ou combinada"""
    
    # Verificar se é G4 vs Z4
    is_g4_vs_z4 = (home_position <= 4 and away_position >= 17) or \
                  (away_position <= 4 and home_position >= 17)
    
    # Verificar se aposta individual é válida
    is_valid, model = betting_models.is_individual_bet_valid(
        market=market_score.market,
        direction=market_score.direction,
        line=market_score.line,
        score=market_score.score,
        is_g4_vs_z4=is_g4_vs_z4
    )
    
    if is_valid:
        return "individual", model
    else:
        return "combined", None
```

---

## 📝 **STATUS**

- ✅ **Arquivo criado**: `models/betting_models.py`
- ✅ **Todas as regras implementadas**
- ✅ **Sistema de verificação funcionando**
- ⏳ **Aguardando integração com o bot**

---

**📊 Data: 14/10/2025 - 23:30**
**🎯 Status: Sistema de Modelos Implementado**
**📋 Próximo: Integração com o Bot**

