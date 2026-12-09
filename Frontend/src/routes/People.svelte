<script>
    import { onMount } from 'svelte';
    import { get, post } from '../lib/api.svelte';
    import Overlay from '../components/Overlay.svelte';
    import UserForm from '../components/UserForm.svelte';

    let users = $state([]);
    let show_user_form = $state(false);

	function hideUserForm(ev){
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

	function showUserForm(ev){
		show_user_form = true;
	}

    onMount(load);
</script>

<h1>People</h1>
{#if show_user_form}
<Overlay on_close={hideUserForm}>
    User Form
    <UserForm {onSave} />
</Overlay>
{/if}
<button onclick={showUserForm}>Add User</button>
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