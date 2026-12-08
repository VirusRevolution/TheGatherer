<script>
    import { onMount }   from 'svelte';
    import { get, post } from '../lib/api.svelte';
    import { user }      from '../lib/user.svelte';

    import UserDisplay from '../components/UserDisplay.svelte';
    import UserSelector from '../components/UserSelector.svelte';

    let batches = $state([]);
    let responsible = $state(null);
    let new_batch = $state({
        id : "",
        virus : "",
        responsible_person : ""
    })

    let disabled = $derived(!new_batch.id || !new_batch.virus | !new_batch.responsible_person);

    function commit(user){
        new_batch.responsible_person = user.email;
    }

    async function createBatch(ev){
        const email = new_batch.responsible_person;
        const resp = await post('batch', new_batch);

        if (resp.ok) {
            batches.push(await resp.json());
        } // TODO: error handling
    }

    async function loadBatches(){
        const resp = await get('batch');
        if (resp.ok){
            batches = await resp.json();
        } else {
            console.error('No error handler for loadBatches(…)'); // TODO
        }
    }

    onMount(loadBatches);
</script>

<h1>Batches</h1>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Virus</th>
            <th>Responsible person</th>
            <th>Created at</th>
        </tr>
    </thead>
    <tbody>
    {#if user.is_admin }
    <tr>
        <td>
            <input type="text" bind:value={new_batch.id} />
        </td>
        <td>
            <input type="text" bind:value={new_batch.virus} />
        </td>
        <td>
            <UserSelector {commit} bind:user={responsible} />
        </td>
        <td>
            <button onclick={createBatch} {disabled}>create new batch</button>
        </td>
    </tr>
    {/if}
    {#each batches as batch(batch.id)}
        <tr>
            <td>{batch.id}</td>
            <td>{batch.virus}</td>
            <td>
                <UserDisplay id={batch.responsible_person} />
            </td>
            <td>{batch.creation_time.replace('T', ' ')}</td>
        </tr>
    {/each}
    </tbody>
</table>

<!-- <pre style="text-align: left">new batch:<code>{JSON.stringify(new_batch,null,2)}</code></pre><!-- -->


<!--<pre style="text-align: left">Responsible:<code>{JSON.stringify(responsible, null, 2)}</code></pre><!-- -->