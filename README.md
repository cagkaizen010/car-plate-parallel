# Car Plate Recognition using Parallel Programming
Parallelism project for CSC611M

## Architecture

### Parallelism
The code utilizes Python's built-in library, ```concurrent.futures```, to implement parallelism. <br/>
#### Worker Pool creation
```with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:```</br>
```ProcessPool``` is used because we want completely separate processes for handling image processing.

#### Task Dispatch and Results Compilation
`executor.submit()` returns a `Future` object for all images.

`as_completed()` acts as a listener. When a worker finishes an image, `for future in concurrent.futures.as_completed(future_to_image):` catches it and `.result()` extracts the data.
## Analysis and Performance

### DLSU Cloud Server
On the cloud server, we measured the runs between one and two worker threads.

For a single worker thread,
```
Total processing time: 30.07
Processes used: 1
```

For two worker threads,
```
Total processing time: 16.93
Processes used: 2
```

## Authors
Kaizen Edwin Rodriguez</br>
Frances Danielle Solis

# Car Plate Recognition using Parallel Programming

## Architecture

### Parallelism
The code utilizes Python's built-in library, ```concurrent.futures```, 


# # Concepts

## Analysis and Performance


## Authors
Kaizen Edwin Rodriguez</br>
Frances Danielle Solis
