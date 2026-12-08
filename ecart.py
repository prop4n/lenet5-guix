import sys

import torch

a = torch.load(sys.argv[1])
b = torch.load(sys.argv[2])

total = differents = 0
ecart_max = 0.0
for nom in a:
    diff = (a[nom] - b[nom]).abs()
    total += diff.numel()
    differents += (diff > 0).sum().item()
    ecart_max = max(ecart_max, diff.max().item())

taille = torch.cat([t.flatten().abs() for t in a.values()]).mean().item()
print("Poids différents :", differents, "sur", total)
print("Plus grand écart :", ecart_max)
print("Taille moyenne d'un poids :", taille)
