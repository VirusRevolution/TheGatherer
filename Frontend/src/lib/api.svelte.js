const api_base = construct_api_url();

function construct_api_url(){
	let url = window.location.origin + '/';
	if (url.includes(':5173/')) url = url.replace(':5173/',':8000/')
    return url+'api/';
}

export function drop(endpoint,data){
	return fetch(api_base+endpoint,{
		credentials: 'include',
		method: 'DELETE',
		headers: {
			"Content-Type": "application/json"
		},
		body: JSON.stringify(data)
	})
}


export function get(endpoint){
	return fetch(api_base+endpoint,{
		credentials: 'include',
		method: 'GET',
		headers: {
			"Content-Type": "application/json"
		}
	})
}

export function post(endpoint, data){
	return send('POST', endpoint, data);
}

export function put(endpoint, data){
	return send('PUT', endpoint, data);
}

function send(method, endpoint, data){
	// this will send data as JSON, unless it is FormData. In that case, it will be sent as multipart
	const isFormData = data instanceof FormData;
	console.log('posting ',data);
	const options = {
		credentials: 'include',
		method:      method,
		body:        isFormData ? data : JSON.stringify(data)
	};
	if (!isFormData) options.headers = { "Content-Type": "application/json" };
	console.log({options});
	return fetch(api_base+endpoint, options);
}
