<script>
	import Experiments           from './Experiments.svelte';
	import ExperimentDisplay     from './ExperimentDisplay.svelte';
	import InfectionBatchDisplay from './infection/BatchDisplay.svelte';
	import UserDisplay           from './UserDisplay.svelte';

	let { batch } = $props();
    let experiment = $state(null);
</script>

<section class="batch {experiment?'slim':''}">
    <h1>Experiment {batch.id}</h1>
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

    <Experiments batch_id={batch.id} bind:selected={experiment} />
</section>

{#if experiment}
{#key experiment.id}
<ExperimentDisplay {experiment} />
{/key}
{/if}