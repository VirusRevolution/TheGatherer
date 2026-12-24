<script>
	import { user } from '../lib/user.svelte';
	import BatchForm             from './BatchForm.svelte';
	import Overlay               from './Overlay.svelte';
	import InfectionBatchDisplay from './infection/BatchDisplay.svelte';
	import UserDisplay           from './UserDisplay.svelte';

	let { batch, onUpdate, onAddTechnique } = $props();
    let showDetails = $state(false);
    let editing = $state(false);

    function closeEdit(){
        editing = false;
    }

    function onSave(updated){
        onUpdate(updated);
        closeEdit();
    }
</script>

<section class="experiment-detail">
    <h1>Experiment: {batch.id}</h1>
    <div class="detail-actions">
        <button aria-expanded={showDetails} onclick={() => showDetails = !showDetails}>
            {showDetails ? 'Hide' : 'Show'} experiment details
        </button>
        {#if user.is_admin}
        <button onclick={() => editing = true}>Edit experiment details</button>
        {/if}
    </div>
    {#if showDetails}
        <table>
            <tbody>
                <tr>
                    <th>ID</th>
                    <td>{batch.id}</td>
                </tr>
                <tr>
                    <th>Virus</th>
                    <td>{batch.virus}</td>
                </tr>
                <tr>
                    <th>Responsible person</th>
                    <td>
                        <UserDisplay id={batch.responsible_person} />
                    </td>
                </tr>
            </tbody>
        </table>

        <InfectionBatchDisplay {batch} />
    {/if}

    <div class="techniques">
        <h2>Techniques</h2>
        {#if user.is_admin}<button onclick={onAddTechnique}>Add New Technique</button>{/if}
    </div>
</section>

{#if editing}
<Overlay overlayClosed={closeEdit} fixed>
    <BatchForm batch_id={batch.id} {onSave} />
</Overlay>
{/if}

<style>
    .experiment-detail {
        display: block;
        text-align: left;
    }
    h1, .techniques h2 {
        font-size: 2rem;
    }
    .detail-actions {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: .5rem;
    }
    .techniques {
        text-align: center;
    }
    .experiment-detail :global(table) {
        border-collapse: collapse;
        margin: 1rem auto;
    }
    .experiment-detail :global(th), .experiment-detail :global(td) {
        border: 1px solid #999;
        padding: .5rem 1rem;
    }
</style>
