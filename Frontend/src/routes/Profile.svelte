<script>
    import { post } from '../lib/api.svelte';
    import { user } from '../lib/user.svelte';

    import AutoForm from '../components/AutoForm.svelte';
	import Overlay from '../components/Overlay.svelte';

	const template = { User : JSON.parse(JSON.stringify(user)) };

	function onSave(savedUser){
		for (let [k,v] of Object.entries(savedUser)) user[k] = v;
	}

	async function update(data){
	    let current_user_changes_id = data.user.id != user.id;
		const resp = await post(`user/${user.id}`, data.user);
		if (resp.ok) {
			if (current_user_changes_id) {
				logout();
				return;
			}
			onSave(await resp.json());
		}
	}
</script>

<style>
    section{
        width: 500px;
        margin-left: calc(50% - 250px);
    }
</style>

<section>
    <h2>Edit you personal data</h2>
    <AutoForm button="Update user data" model_names="User" onSave={update} {template} />
</section>