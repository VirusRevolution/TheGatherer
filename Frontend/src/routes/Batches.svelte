<script>
    import { onMount, tick } from 'svelte';
    import { get } from '../lib/api.svelte';
    import { user } from '../lib/user.svelte';

    import BatchForm from '../components/BatchForm.svelte';
    import BatchDisplay from '../components/BatchDisplay.svelte';
    import Experiments from '../components/Experiments.svelte';
    import ExperimentDisplay from '../components/ExperimentDisplay.svelte';
    import Overlay from '../components/Overlay.svelte';
    import UserDisplay from '../components/UserDisplay.svelte';

    let batches = $state([]);
    let show_batch_form = $state(false);
    let selected_batch = $state(null);
    let selected_technique = $state(null);
    let technique_form = $state(null);
    let tableRegion = $state();

    async function loadBatches(){
        const resp = await get('batch');
        if (resp.ok){
            batches = await resp.json();
        } else console.error('No error handler for loadBatches(…)'); // TODO
    }

    function showBatchForm(){
        show_batch_form = true;
    }

    function onSave(batch){
        batches.push(batch);
        show_batch_form = false;
    }

    function onUpdate(batch){
        batches = batches.map(entry => entry.id === batch.id ? batch : entry);
        if (selected_batch?.id === batch.id) selected_batch = batch;
    }

    async function selectBatch(batch){
        selected_batch = batch;
        selected_technique = null;
        if (!batch){
            await tick();
            tableRegion?.focus();
        }
    }

    onMount(loadBatches);
</script>

{#if selected_batch}
<div class="experiment-browser">
    <Experiments {batches} batch={selected_batch} bind:selected={selected_technique}
        bind:form={technique_form} onSelect={selectBatch} onAddExperiment={user.is_admin ? showBatchForm : null} />
    <div class="record">
        {#if selected_technique}
        {#key selected_technique.id}
        <ExperimentDisplay experiment={selected_technique} onEdit={() => technique_form = 'edit'} />
        {/key}
        {:else}
        {#key selected_batch.id}
        <BatchDisplay batch={selected_batch} {onUpdate} onAddTechnique={() => technique_form = 'add'} />
        {/key}
        {/if}
    </div>
</div>
{:else}
<section class="batches">
    <h1>Experiments</h1>
    {#if user.is_admin}
    <button onclick={showBatchForm}>Add New Experiment</button>
    {/if}
    <!-- svelte-ignore a11y_no_noninteractive_tabindex (Allow keyboard users to scroll the table.) -->
    <div class="table-scroll" role="region" aria-label="Experiment table" tabindex="0" bind:this={tableRegion}>
        <table>
            <caption>List of experiments</caption>
            <thead>
                <tr>
                    <th scope="col">ID</th>
                    <th scope="col">Virus</th>
                    <th scope="col">Responsible person</th>
                    <th scope="col">Created at</th>
                </tr>
            </thead>
            <tbody>
            {#each batches as batch (batch.id)}
                <tr>
                    <td><button onclick={() => selectBatch(batch)}>{batch.id}</button></td>
                    <td>{batch.virus}</td>
                    <td><UserDisplay id={batch.responsible_person} /></td>
                    <td>{batch.creation_time.replace('T', ' ')}</td>
                </tr>
            {/each}
            </tbody>
        </table>
    </div>
</section>
{/if}

{#if show_batch_form}
<Overlay overlayClosed={() => show_batch_form = false} fixed>
    <BatchForm {onSave} />
</Overlay>
{/if}

<style>
    .batches {
        display: block;
    }
    .table-scroll {
        margin: 1.5rem 1rem;
        overflow-x: auto;
    }
    table {
        border-collapse: collapse;
    }
    caption {
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: .5rem;
    }
    th, td {
        border: 1px solid #999;
        padding: .5rem 1rem;
        text-align: left;
        white-space: nowrap;
    }
    .experiment-browser {
        display: grid;
        grid-template-columns: minmax(13rem, 1fr) minmax(0, 4fr);
        gap: 1rem;
        padding: 1rem;
    }
    .record {
        min-width: 0;
        overflow-wrap: anywhere;
    }
    @media (max-width: 42rem) {
        .experiment-browser {
            grid-template-columns: minmax(0, 1fr);
        }
    }
</style>
