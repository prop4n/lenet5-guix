import argparse
import hashlib
import os
import platform
import re
import socket

import torch
import torchvision
from torch import nn
from torch.utils.data import DataLoader
from torchvision import transforms
from torchvision.datasets import MNIST

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, help="graine (sans elle : aléatoire)")
parser.add_argument("--threads", type=int, default=1, help="0 : PyTorch choisit")
parser.add_argument("--epochs", type=int, default=2)
parser.add_argument(
    "--data",
    default=os.path.join(os.environ.get("GUIX_ENVIRONMENT", ""), "share/mnist"),
    help="dossier contenant MNIST/raw",
)
parser.add_argument("--save", help="fichier où enregistrer les poids")
args = parser.parse_args()

if args.seed is not None:
    torch.manual_seed(args.seed)
torch.use_deterministic_algorithms(True)
if args.threads > 0:
    torch.set_num_threads(args.threads)

images = transforms.ToTensor()
train = MNIST(args.data, train=True, transform=images)
test = MNIST(args.data, train=False, transform=images)
train_loader = DataLoader(train, batch_size=64, shuffle=True)
test_loader = DataLoader(test, batch_size=1000)

model = nn.Sequential(
    nn.Conv2d(1, 6, 5, padding=2), nn.Tanh(), nn.AvgPool2d(2),
    nn.Conv2d(6, 16, 5), nn.Tanh(), nn.AvgPool2d(2),
    nn.Flatten(),
    nn.Linear(16 * 5 * 5, 120), nn.Tanh(),
    nn.Linear(120, 84), nn.Tanh(),
    nn.Linear(84, 10),
)
optimizer = torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(args.epochs):
    model.train()
    for x, y in train_loader:
        optimizer.zero_grad()
        loss_fn(model(x), y).backward()
        optimizer.step()

model.eval()
correct = 0
with torch.no_grad():
    for x, y in test_loader:
        correct += (model(x).argmax(1) == y).sum().item()

h = hashlib.sha256()
for name, tensor in model.state_dict().items():
    h.update(name.encode())
    h.update(tensor.numpy().tobytes())

cpu = next(
    (l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")),
    platform.processor(),
)

environnement = os.environ.get("GUIX_ENVIRONMENT") or os.path.realpath(
    os.environ.get("GUIX_PROFILE", "")
)
canaux = os.path.join(os.path.dirname(os.path.abspath(__file__)), "channels.scm")
commit = re.search(r'\(commit\s+"([0-9a-f]+)"\)', open(canaux).read()).group(1)

if args.save:
    torch.save(model.state_dict(), args.save)

print("Guix        :", commit, "(channels.scm)")
print("Profil      :", environnement)
print("Machine     :", socket.gethostname())
print("Processeur  :", cpu)
print("Python      :", platform.python_version())
print("PyTorch     :", torch.__version__)
print("torchvision :", torchvision.__version__)
print("Graine      :", args.seed)
print("Threads     :", torch.get_num_threads())
print("Cœurs       :", len(os.sched_getaffinity(0)), "autorisés sur", os.cpu_count())
print("Précision   :", f"{100 * correct / len(test):.2f} %")
print("Empreinte   :", h.hexdigest())
