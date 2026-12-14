<script>
    import Overlay from './Overlay.svelte';
    import FileForm from './FileForm.svelte';

    let { sample } = $props();
    let files = $derived(loadFiles);
    let overlay = $state(false);
    const context = {
        experiment : sample.experiment_id,
        infection_sample : sample.id
    }

    async function loadFiles(){
// TODO
    }

    function onclick() {
        overlay = true;
    }

    function onUpload(changedSample) {
        sample.files = changedSample.files;
        overlay = false;
        console.log(sample.files);
    }

    function overlayClosed(){
        overlay = false;
    }
</script>

<style>
    tr:nth-child(n+2) th {
        text-align: right;
    }
    td {
        text-align: left;
        padding-right: 20px;
    }
    table {
      border-spacing: 10px 0;
    }
</style>

<section>
    <h1>Infection Experiment: Sample {sample.id}</h1>
    <table>
        <tbody>
        	<tr>
                <th colspan="2">Properties</th>
                <th colspan="2">Virus</th>
                <th colspan="2">Propagation</th>
            </tr>
            <tr>
                <th>ID</th>
                <td>{sample.id}</td>
                <th>Name</th>
                <td>{sample.virus.name}</td>
                <th>Type</th>
                <td>{sample.propagation.type}</td>
            </tr>
            <tr>
                <th>Code</th>
                <td>{sample.sample_code}</td>
                <th>Strain</th>
                <td>{sample.virus.strain}</td>
                <th>Substrate</th>
                <td>{sample.propagation.substrate}</td>
            </tr>
            <tr>
                <th>Host Name</th>
                <td>{sample.host_name}</td>
                <th>Species</th>
                <td>{sample.virus.species}</td>
                <th>Incubation</th>
                <td>{sample.propagation.incubation}</td>
            </tr>
            <tr>
                <th>Providing Institution</th>
                <td>{sample.providing_institution}</td>
                <th>Genus</th>
                <td>{sample.virus.genus}</td>
                <th>Expected Effect</th>
                <td>{sample.propagation.expected_effect}</td>
            </tr>
            <tr>
                <th>Providing Date</th>
                <td>{sample?.providing_date?.replace('T',' ')}</td>
                <th>Family</th>
                <td>{sample.virus.family}</td>
            </tr>
            <tr>
                <th>Reference DOI</th>
                <td>{sample.reference_doi}</td>
                <th>Order</th>
                <td>{sample.virus.order}</td>
                <td rowspan="2">
                    <button {onclick}>Add file</button>
                </td>
            </tr>
        </tbody>
    </table>
    <p>{sample.notes}</p>
    <hr/>
    <table>
        <thead>
            <tr>
                <th>File name</th>
                <th>ID</th>
            </tr>
        </thead>
        <tbody>
            {#each sample.files as file}
            <tr>
                <td></td>
                <td>{file}</td>
            </tr>
            {/each}
        </tbody>
    </table>
</section>

{#if overlay}
<Overlay {overlayClosed} >
    <FileForm caption="Add file to sample {sample.id}" target="infection/experiment/{sample.experiment_id}/sample/{sample.id}" {onUpload} />
</Overlay>
{/if}

<pre>
    <code>
        {JSON.stringify(sample, null, 2)}
    </code>
</pre>