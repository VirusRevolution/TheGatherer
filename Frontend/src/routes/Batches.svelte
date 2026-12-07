<script>
    import { onMount } from 'svelte';
    import { get } from '../lib/api.svelte';

    let batches = $state({});

    async function loadBatches(){
        const resp = await get('batch');
        if (resp.ok){
        } else {
            console.error('No error handler for loadBatches(…)'); // TODO
        }
    }

    onMount(loadBatches);
</script>

<h1>Batches</h1>

<table>
    <thead>

    </thead>
    <tbody>

    </tbody>
</table>