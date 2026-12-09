<script>
    import { onMount } from 'svelte';
    import { get } from '../lib/api.svelte';

    let users = $state([]);

    async function load(){
        const resp = await get('user');
        if (resp.ok) users = await resp.json();
    }

    onMount(load);
</script>

<h1>People</h1>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Projects</th>
            <th>Admin</th>
        </tr>
    </thead>
    <tbody>
        {#each users as user,i}
        <tr>
            <td>{user.email}</td>
            <td>{user.name}</td>
            <td>[]</td>
            <td>{user.is_admin?'✓':'⨯'}</td>
        </tr>
        {/each}
    </tbody>
</table>