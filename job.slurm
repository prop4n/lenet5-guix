#!/bin/bash
#SBATCH --job-name=lenet5
#SBATCH --partition=short
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --output=lenet5-%j.out

source /opt/softs/utils/guix-start.sh
PROFIL=$GUIX_USER_PROFILE_DIR/lenet5
export GUIX_PROFILE=$PROFIL
source $PROFIL/etc/profile

python3 -s lenet5.py --data $PROFIL/share/mnist "$@"
