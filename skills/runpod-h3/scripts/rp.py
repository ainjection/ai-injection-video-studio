"""Tiny RunPod GraphQL helper. Reads RUNPOD_API_KEY from the environment (or a .runpod.env file next to this script). Never prints it."""
import os, re, json, urllib.request

def _key():
    if os.environ.get("RUNPOD_API_KEY"):
        return os.environ["RUNPOD_API_KEY"].strip()
    txt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".runpod.env"), encoding="utf-8", errors="replace").read()
    return re.search(r"RUNPOD_API_KEY\s*=\s*(\S+)", txt).group(1).strip().strip('"').strip("'")

def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request("https://api.runpod.io/graphql", data=body, headers={
        "Authorization": "Bearer " + _key(), "Content-Type": "application/json", "User-Agent": "python"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        d = {"errors": [{"message": "HTTP %s %s" % (e.code, e.read().decode(errors="replace")[:500])}]}
    if d.get("errors"):
        raise RuntimeError(json.dumps(d["errors"])[:800])
    return d["data"]

if __name__ == "__main__":
    me = gql("query { myself { clientBalance pods { id name desiredStatus } endpoints { id name createdAt workersMin workersMax templateId } networkVolumes { id name size } } }")["myself"]
    print(json.dumps(me, indent=1))
