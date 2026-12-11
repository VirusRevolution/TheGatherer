<script>
    import { user } from '../lib/user.svelte';

	import Overlay from '../components/Overlay.svelte';
	import UserForm from '../components/UserForm.svelte';

	function onSave(savedUser){
		for (let [k,v] of Object.entries(savedUser)) user[k] = v;
	}
</script>

<style>
    section{
        width: 500px;
        margin-left: calc(50% - 250px);
    }
</style>

<section>
<UserForm user_id={user.id} {onSave} />
</section>