#!/usr/bin/env bash
set -euo pipefail

export OS_AUTH_URL="${OS_AUTH_URL:-http://controller:5000/v3}"
export OS_PROJECT_NAME="${OS_PROJECT_NAME:-cloud_lab}"
export OS_USERNAME="${OS_USERNAME:-student}"
export OS_USER_DOMAIN_NAME="Default"
export OS_PROJECT_DOMAIN_NAME="Default"
export OS_IDENTITY_API_VERSION=3

openstack container create clc-lab-bucket
printf "id,service,region\n1,Swift,RegionOne\n2,Cinder,RegionOne\n" > sample_dataset.csv
openstack object create clc-lab-bucket sample_dataset.csv
openstack object list clc-lab-bucket
openstack object show clc-lab-bucket sample_dataset.csv
openstack object save clc-lab-bucket sample_dataset.csv --file restored_dataset.csv

openstack volume create --size 5 --description "Cloud lab persistent volume" clc-data-vol
openstack volume list
openstack volume show clc-data-vol
openstack volume snapshot create --volume clc-data-vol clc-data-snap1
openstack volume snapshot list
