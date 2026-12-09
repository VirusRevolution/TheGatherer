<script>
    import { onMount } from 'svelte';
    import { get, post } from '../lib/api.svelte';

    let users = $state([]);
    let new_user = $state({
        id : "",
        name  : ""
    });

    async function addUser(){
        const resp = await post('user', new_user);
        if (resp.ok) users.push(await resp.json());
    }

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
            <th>ID (email)</th>
            <th>Name</th>
            <th>Projects</th>
            <th>Admin</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>
                <input type="email" bind:value={new_user.id} placeholder="Email address"/>
            </td>
            <td>
                <input type="email" bind:value={new_user.name} placeholder="Name" />
            </td>
            <td>t.b.d.</td>
            <td>
                <button onclick={addUser}>Create new user</button>
            </td>
        </tr>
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