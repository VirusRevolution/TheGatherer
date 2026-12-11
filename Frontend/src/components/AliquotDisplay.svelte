<script>
	import BatchDisplay      from './BatchDisplay.svelte';
	import Experiments       from './Experiments.svelte';
	import ExperimentDisplay from './ExperimentDisplay.svelte';
	import InfectionExperiments from './InfectionExperiments.svelte';
	import UserDisplay       from './UserDisplay.svelte';

	let { aliquot, batch } = $props();
    let experiment = $state(null);

    function resetOnAliquotChange(){
		if (aliquot) experiment = null;
    }

	$effect(resetOnAliquotChange);
</script>

<section class="aliquot {experiment?'slim':''}">
    <h1>Aliquot {aliquot.id}</h1>

    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{aliquot.id}</td>
            </tr>
            <tr>
                <th>Batch</th>
                <td>{aliquot.batch_id}</td>
            </tr>
            <tr>
                <th>Responsible person</th>
                <td>
                    <UserDisplay id={aliquot.responsible_person} />
                </td>
            </tr>
        </tbody>
    </table>

    <Experiments {aliquot} bind:selected={experiment} />
    <InfectionExperiments {batch} {aliquot} />
</section>

{#if experiment}
<ExperimentDisplay {experiment} />
{/if}