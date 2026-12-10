<script>
	import Aliquots from './Aliquots.svelte';
	import AliquotDisplay from './AliquotDisplay.svelte';
	import InfectionExperiments from './InfectionExperiments.svelte';
	import UserDisplay from './UserDisplay.svelte';
	let { batch } = $props();
    let aliquot = $state(null);
	let showInfections = $state(false);

    function resetOnBatchChange(){
		if (batch) aliquot = null;
    }

	$effect(resetOnBatchChange);
</script>

<section class="batch {aliquot?'slim':''}">
    <h1>Batch {batch.id}</h1>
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

    <button aria-pressed={!showInfections} onclick={() => showInfections = false}>Aliquots</button>
    <button aria-pressed={showInfections} onclick={() => showInfections = true}>Infection experiments</button>

    {#if showInfections}
    <InfectionExperiments {batch} />
    {:else}
    <Aliquots {batch} bind:selected={aliquot} />
    {/if}
</section>

{#if aliquot}
<AliquotDisplay {aliquot} />
{/if}