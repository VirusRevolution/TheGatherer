export const user = $state({
    name : null,
});

export async function logout(ev = null){
	await cookieStore.delete('session_id');
	user.name = null;
}