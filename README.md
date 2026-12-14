# AI race game model

Two developers race to deploy a powerful AI system. Each decides how much safety work to keep. Cutting safety makes a developer faster and makes a disaster more likely if that developer wins. This repo solves for the equilibrium level of safety and tests three levers a regulator could pull: benefit sharing, a safety floor with weak verification, and a safety floor with credible verification.

## Connection to the research

This is the applied side of "Governing the Swarm: Races, Agents and the Architecture of AI Oversight" (Rehman, 2026), which treats the race between firms and between states as one of the forces shaping AI governance and argues that haste is not worth buying by abandoning verification. The model is a simplified version of the one in Armstrong, Bostrom and Shulman (2016), "Racing to the precipice: a model of artificial intelligence development", AI and Society 31(2).

## What it finds

| Policy | Equilibrium safety | Probability of disaster |
|---|---|---|
| Winner takes all race | 0.30 | 0.42 |
| Benefit sharing | 0.70 | 0.18 |
| Safety floor of 0.9, token verification | 0.40 | 0.36 |
| Safety floor of 0.9, credible verification | 0.90 | 0.06 |

Three results stand out. First, safety collapses with enmity, meaning how much each side loses if the other wins. When a developer is content with a safe win by its rival, both keep full safety. Second, a safety standard that is rarely checked barely moves the outcome, because the low safety equilibrium survives alongside the compliant one. A standard with a real chance of detection removes it. Third, a close race is the dangerous one. As the leader's capability advantage grows it can afford more safety, while the follower cuts safety further in a gamble to catch up.

## How to run

```
pip install -r requirements.txt
python race.py
pytest
```

## Outputs

`outputs/policy_comparison.csv`, `outputs/enmity_sweep.csv` and `outputs/gap_sweep.csv` hold the equilibrium results. `outputs/race_results.png` has three panels: safety against enmity, safety against capability lead, and disaster probability under each policy.

## How the model works

Each developer picks safety effort between 0 and 1. The chance of deploying first is a logistic function of capability lead plus the speed gained by cutting safety. If the winner kept safety s, a disaster happens with probability 0.6 times (1 minus s). A developer gets 1 for winning safely, (1 minus enmity) if its rival wins safely, and 0 in a disaster. Under a safety floor, a developer below the floor is caught with some probability and stopped, and the other deploys. The script builds the payoff table on a grid of 21 safety levels and finds the pure strategy Nash equilibria. Where there are several it reports the least safe one, so the policy results are a worst case.

## Limitations

This is a stylised model with two players, one decision and complete information. Real developers do not know each other's safety effort, which is the whole problem verification is meant to solve. Being caught here means losing the race outright, which makes even modest detection look powerful. A softer penalty would need a higher detection rate. The parameters in `params.json` are illustrative and the numbers should be read as comparisons between policies, not forecasts.

Saif Rehman, MMAI, Smith School of Business, Queen's University
