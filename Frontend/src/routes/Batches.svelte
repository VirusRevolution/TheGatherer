<script>
    import { onMount } from 'svelte';
    import { get, post } from '../lib/api.svelte';
    import { user } from '../lib/user.svelte';

    let batches = $state({});
    let new_batch = $state({
        id : "",
        virus : "",
        responsible_person : ""
    })

    async function createBatch(ev){
        let resp = await post('batch', new_batch);

        if (resp.ok) {
            // TODO: post to /api/batch should return the new batch object including creation time
            // new_batch = await resp.json();
            batches.push(new_batch);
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
            <input type="text" bind:value={new_batch.responsible_person} />
        </td>
        <td>
            <button onclick={createBatch}>crate new batch</button>
        </td>
    </tr>
    {/if}
    {#each batches as batch(batch.id)}
        <tr>
            <td>{batch.id}</td>
            <td>{batch.virus}</td>
            <td>{batch.responsible_person.name} ({batch.responsible_person.email})</td>
            <td>{batch.creation_time.replace('T', ' ')}</td>
        </tr>
    {/each}
    </tbody>
</table>

<!--
<pre style="text-align: left"><code>{JSON.stringify(batches,null,2)}</code></pre><!-- -->