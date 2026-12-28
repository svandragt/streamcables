# Introduction

StreamCables connects to audio streams and sends the metadata to other places. It's built mainly to post track lists to social media, and it's written for extensibility so it can read from and write to multiple services.

Currently it supports these readers:

  - Icecast
  - SHOUTcast

Currently it supports these writers:

  - stdout (the screen)
  - Twitter

Feel free to submit a pull request if your workflow is missing.

# Setup

StreamCables requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).
Install it as follows:

```
git clone <repository url> streamcables
cd streamcables
uv sync
```

Run the program as follows:

```
uv run streamcables
# shorter version
make run
```

# Settings and configuration

On first run, StreamCables asks you to create a settings file, and prints the expected location to the screen. This settings file must contain one reader and one or more writers. To use the Twitter functionality, you need a registered Twitter developer account and application, which gives you the key and secret.

Example settings.toml:

```
[main]
reader = 'icecast'
writers = ['stdout', 'twitter']
refresh-rate = 20

[icecast]
url="http://localhost:8000/status.xsl"

[twitter]
consumer-key="Your twitter app consumer key"
consumer-secret="Your twitter app consumer secret"
```

## SHOUTcast

Set `reader = 'shoutcast'` under `[main]` and add the public status URL for your stream:

```toml
[shoutcast]
url = "http://localhost:8000/stats?sid=1&json=1"
```

For DNAS 2.x, replace `sid=1` with your stream ID and keep `json=1`. For legacy servers, use the `/7.html` URL instead. If the source is offline or has no current title, StreamCables skips that poll and tries again at the next refresh.

For details on how readers and writers work, and how to add your own, see [AGENTS.md](AGENTS.md#architecture).
