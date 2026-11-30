# Frontend Deployment
resource "kubernetes_deployment" "frontend_deployment" {
  metadata {
    name = "frontend-deployment"
  }

  spec {
    replicas = 2

    selector {
      match_labels = {
        app = "frontend"
      }
    }

    template {
      metadata {
        labels = {
          app = "frontend"
        }
      }

      spec {
        security_context {
          run_as_non_root = true
          run_as_user     = 1000
        }

        container {
          name  = "frontend"
          image = "hassoun2026/eventmanager-frontend:latest"

          resources {
            limits = {
              cpu    = "500m"
              memory = "512Mi"
            }
          }

          port {
            container_port = 80
          }

          env {
            name  = "VITE_API_BASE_URL"
            value = "http://100.112.80.77:8000"
          }
        }
      }
    }
  }
}

# Frontend Service
resource "kubernetes_service" "frontend_service" {
  metadata {
    name = "frontend-service"
  }

  spec {
    type = "LoadBalancer"

    selector = {
      app = "frontend"
    }

    port {
      port        = 80
      target_port = 80
      protocol    = "TCP"
    }
  }
}
