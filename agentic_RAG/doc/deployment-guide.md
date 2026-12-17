# Deployment Guide

Blue-green deployments reduce release risk by keeping the previous version
available while the new version is validated. Route a small amount of traffic
to the new version first, verify health checks, then shift traffic gradually.

Rollback means shifting traffic back to the previous healthy version. The
agent may explain this guide, but it must not deploy or roll back systems.