output "service_name" {
  value = kubernetes_service.frontend_service.metadata[0].name
}

output "deployment_name" {
  value = kubernetes_deployment.frontend_deployment.metadata[0].name
}