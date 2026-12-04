export const user = $state({
    name : null,
});

export function logout(ev = null){
	document.cookie = "session_id=; Max-Age=0; Path=/; SameSite=Lax";
	user.name = null;
}