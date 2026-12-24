<script>
	import { user } from '../lib/user.svelte';
	import BatchForm             from './BatchForm.svelte';
	import Overlay               from './Overlay.svelte';
	import Experiments           from './Experiments.svelte';
	import ExperimentDisplay     from './ExperimentDisplay.svelte';
	import InfectionBatchDisplay from './infection/BatchDisplay.svelte';
	import UserDisplay           from './UserDisplay.svelte';

	let { batch, onUpdate } = $props();
    let experiment = $state(null);
    let editing = $state(false);
    let editingTechnique = $state(false);

    function closeEdit(){
        editing = false;
    }

    function onSave(updated){
        onUpdate(updated);
        closeEdit();
    }
</script>

<section class="batch {experiment?'slim':''}">
    <h1>Experiment {batch.id}</h1>
    {#if user.is_admin}
    <button onclick={() => editing = true}>Edit Experiment</button>
    {/if}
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

    <Experiments batch_id={batch.id} bind:selected={experiment} bind:editing={editingTechnique} />
</section>

{#if editing}
<Overlay overlayClosed={closeEdit} fixed>
    <BatchForm batch_id={batch.id} {onSave} />
</Overlay>
{/if}

{#if experiment}
{#key experiment.id}
<ExperimentDisplay {experiment} onEdit={() => editingTechnique = true} />
{/key}
{/if}