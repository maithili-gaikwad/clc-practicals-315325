#!/usr/bin/env bash
set -euo pipefail

openstack domain create --description "Academic Cloud Domain" college_domain
openstack project create --domain college_domain --description "Semester 5 Cloud Lab" sem5_cloud_project

openstack role create admin || true
openstack role create member || true
openstack role create reader || true

openstack user create --domain college_domain --password-prompt cloud_admin
openstack user create --domain college_domain --password-prompt dev_user
openstack user create --domain college_domain --password-prompt auditor_user

openstack role add --project sem5_cloud_project --user cloud_admin admin
openstack role add --project sem5_cloud_project --user dev_user member
openstack role add --project sem5_cloud_project --user auditor_user reader

openstack role assignment list --project sem5_cloud_project --names
openstack token issue
