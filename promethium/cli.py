"""Run a reproducible local example without external API calls."""
import argparse
import json
import uuid
from .service import Service
from .templates import support_template, software_template

def main():
    parser = argparse.ArgumentParser(description="Promethium offline reference")
    parser.add_argument("template", choices=["support", "software"])
    args = parser.parse_args()
    service = Service(":memory:")
    try:
        config = support_template() if args.template == "support" else software_template()
        deployment = service.deploy(config)
        event = "My card was charged but my order is not confirmed." if args.template == "support" else "Build count_vowels for the fixed example."
        run = service.run(deployment["id"], uuid.uuid4().hex, event)
        print(json.dumps(run, indent=2))
        # This CLI uses a synthetic fixture, but still requires explicit approval.
        if run["status"] == "awaiting_approval":
            try:
                approved = input("Record local draft? [y/N] ").strip().lower() == "y"
            except EOFError:
                approved = False
            print(json.dumps(service.decide(run["id"], approved), indent=2))
    finally:
        service.close()

if __name__ == "__main__":
    main()
