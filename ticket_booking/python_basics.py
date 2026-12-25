# To run FastAPI, uvicorn api:app --reload. To stop the server press CTRL+ C.

# To open venv, use venv\Scripts\activate in terminal. to close type deactivate

''' A path parameter is a variable embedded directly in a URL that allows you to pass information to an API. Like in our API we have @app.get("/events/{event_id}/seats"). Here, {event_id} is a path parameter.
Suppose someone visits: http://127.0.0.1:8000/events/2/seats. FastAPI automatically:

Recognizes that 2 corresponds to {event_id}.
Converts "2" into an integer because we specified event_id: int.
Calls get_seats(event_id=2)'''


''' 
@ indicates a Python decorator.
An endpoint is a specific URL (together with an HTTP method) through which a client can interact with your API. Its like an entry point into our backend application.

@app.get("/")   # When someone sends an HTTP GET request to this URL, execute the function immediately below this decorator.
def home():
    return {"message": "Ticket booking API is running"} '''


'''
Https has various methods
Method	     Purpose       Example
GET	    Retrieve data	   View available seats
POST	Create something	Book a ticket
PUT	    Replace something	Replace booking details
PATCH  Partially update something	Change a booking field
DELETE	Delete something	Cancel a booking
'''


'''
HTTP Codes
2xx: Success
3xx: Redirection
4xx: Client Errors
5xx: Server Errors

201 Created: the server successfully processed a request and created a new resource
202	Accepted:  Request accepted for processing, but processing isn't necessarily complete
301	Moved Permanently:  Resource permanently moved to another URL
400	Bad Request	  Invalid request
401	Unauthorized	Authentication required or invalid
403	Forbidden	Client lacks permission
404	Not Found	Requested resource doesn't exist
409	Conflict   Request conflicts with current resource state

'''
# pytest -v is used to run test_api.py which is used to test the api endpoints