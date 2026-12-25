import os
import sys
import argparse
import runpod
from dotenv import load_dotenv

# Load local environment variables, prioritizing RUNPOD_API_KEY
load_dotenv()

runpod.api_key = os.getenv("RUNPOD_API_KEY")

# ---------------------------------------------------------
# ISOLATION GUARANTEE
# ---------------------------------------------------------
# Any pod created by this manager MUST have this exact prefix.
# Any read/delete operation will ONLY execute if the pod name
# starts with this prefix. This ensures ChatGPT's deployments
# are completely untouched.
POD_NAME_PREFIX = "ai-calc-isolated-node-"
# ---------------------------------------------------------

def ensure_api_key():
    if not runpod.api_key:
        print("ERROR: RUNPOD_API_KEY is not set in the .env file or environment.")
        sys.exit(1)

def list_isolated_pods():
    ensure_api_key()
    try:
        all_pods = runpod.get_pods()
        isolated_pods = [p for p in all_pods if p.get('name', '').startswith(POD_NAME_PREFIX)]
        
        print(f"Found {len(isolated_pods)} isolated pods.")
        for pod in isolated_pods:
            status = pod.get('desiredStatus', 'UNKNOWN')
            print(f"- ID: {pod['id']} | Name: {pod['name']} | Status: {status}")
        return isolated_pods
    except Exception as e:
        print(f"Failed to list pods: {e}")
        return []

def deploy_isolated_pod(image_name: str, pod_name_suffix: str = "1"):
    ensure_api_key()
    
    full_pod_name = f"{POD_NAME_PREFIX}{pod_name_suffix}"
    
    print(f"Deploying new isolated pod: {full_pod_name} using image {image_name}...")
    
    try:
        # Spin up a pod using a very cheap GPU or CPU instance for API proxying
        new_pod = runpod.create_pod(
            name=full_pod_name,
            image_name=image_name,
            gpu_type_id="NVIDIA RTX 3070", # Very cheap GPU, often $0.15/hr, more than enough for API proxying
            cloud_type="SECURE",
            ports="8000/http",
            volume_in_gb=10,
            container_disk_in_gb=10
        )
        print(f"Pod deployed successfully! ID: {new_pod['id']}")
        return new_pod
    except Exception as e:
        print(f"Deployment failed: {e}")
        return None

def terminate_isolated_pod(pod_id: str):
    ensure_api_key()
    # First, verify it belongs to our isolation group
    pods = list_isolated_pods()
    target = next((p for p in pods if p['id'] == pod_id), None)
    
    if not target:
        print(f"ERROR: Pod {pod_id} not found OR does not start with '{POD_NAME_PREFIX}'.")
        print("Termination aborted to prevent interfering with other deployments.")
        return
        
    print(f"Terminating isolated pod {target['name']} (ID: {pod_id})...")
    try:
        runpod.terminate_pod(pod_id)
        print("Termination successful.")
    except Exception as e:
        print(f"Failed to terminate pod: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Isolated RunPod Manager for AI Calculator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # List command
    parser_list = subparsers.add_parser("list", help="List isolated pods only.")

    # Deploy command
    parser_deploy = subparsers.add_parser("deploy", help="Deploy a new isolated pod.")
    parser_deploy.add_argument("--image", required=True, help="Docker image to deploy (e.g. your-dockerhub/ai-calc:latest)")
    parser_deploy.add_argument("--suffix", default="1", help="Suffix for the pod name")

    # Terminate command
    parser_terminate = subparsers.add_parser("terminate", help="Terminate a specific isolated pod.")
    parser_terminate.add_argument("--id", required=True, help="The RunPod ID of the isolated pod.")

    args = parser_parse_args = parser.parse_args()

    if args.command == "list":
        list_isolated_pods()
    elif args.command == "deploy":
        deploy_isolated_pod(args.image, args.suffix)
    elif args.command == "terminate":
        terminate_isolated_pod(args.id)
