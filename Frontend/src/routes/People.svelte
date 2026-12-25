<script>
    import { onMount } from 'svelte';

    import { get, post } from '../lib/api.svelte';
    import { user }      from '../lib/user.svelte';

    import AutoFrom from '../components/AutoForm.svelte';
    import Overlay  from '../components/Overlay.svelte';
    import UserForm from '../components/UserForm.svelte';

    let users = $state([]);
    let show_user_form = $state(false);
	const template = { is_admin: false, projects: [] };
	function overlayClosed(ev){
		show_user_form = false;
	}

    async function load(){
        const resp = await get('user');
        if (resp.ok) users = await resp.json();
    }

    function onSave(user){
        console.log('added',{user});
        users.push(user);
        show_user_form = false;
    }

    async function saveUser(data){
		const resp = await post('user', data);
		if (resp.ok) onSave(await resp.json());
    }

	function showUserForm(ev){
		show_user_form = true;
	}

    onMount(load);
</script>

<style>
    section{
        width: 100%;
    }
</style>

<section>
    <h1>People</h1>
    {#if user.is_admin}
    {#if show_user_form}
    <Overlay {overlayClosed}>
        <AutoFrom model_name="User" onSave={saveUser} {template} />
        <UserForm {onSave} />
    </Overlay>
    {:else}
    <button onclick={showUserForm}>Add User</button>
    {/if}
    {/if}

    <table>
        <thead>
            <tr>
                <th>Name</th>
                <th>ID (email)</th>
                <th>Projects</th>
                <th>Admin</th>
            </tr>
        </thead>
        <tbody>
            {#each users as user,i}
            <tr>
                <td>{user.name}</td>
                <td>{user.id}</td>
                <td>[]</td>
                <td>{user.is_admin?'✓':'⨯'}</td>
            </tr>
            {/each}
        </tbody>
    </table>
</section>