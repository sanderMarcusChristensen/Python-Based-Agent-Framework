# Ai-Support-poc

### 1. Create & activate venv

``` 
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies
``` 
pip install -r requirements.txt
```

### 3. Start MCP Inspector 

``` 
mcp dev server.py
```

### (Optional)

``` 
python server.py
```


### 4. Connect in Inspector
	•	Transport: STDIO
	•	Command: python
	•	Arguments: server.py
	•	Click Connect

Tools available:
	•	ping
	•	read_file
	•	list_files

### Start the server 

``` 
npx @modelcontextprotocol/inspector --config mcp.json
```