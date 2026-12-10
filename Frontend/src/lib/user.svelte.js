import { get } from './api.svelte.js';

export const user = $state({
    name : null,
});

export function logout(ev = null){
	document.cookie = "session_id=; Max-Age=0; Path=/; SameSite=Lax";
	user.name = null;
}

const user_directory = {}
let userLookupQueue = Promise.resolve();

export async function getUser(id){
	let user = user_directory[id];
	if (!user) {
		const resp = await (userLookupQueue = userLookupQueue.catch(() => {}).then(() => get("user/" + encodeURIComponent(id))));
		if (resp.ok){
			user = await resp.json();
			user_directory[id] = user;
		} else {
			throw new Error("Failed to request user "+id)
		}
	}
	return user;
}