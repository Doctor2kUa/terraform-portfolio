terraform {
  backend "s3" {
    bucket         = "gart-core-terraform-state-bucket"
    key            = "terraform/core-2-0test1/terraform.tfstate"
    region         = "eu-central-1"
    
  }
}