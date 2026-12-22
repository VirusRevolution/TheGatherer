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
        display: block;
        width: min(500px, 100%);
        margin: 0 auto;
        padding: 0 1rem;
        box-sizing: border-box;
    }
</style>

<section>
<UserForm user_id={user.id} {onSave} />
</section>