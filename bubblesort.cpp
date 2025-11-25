#include <iostream>

void bubble_sort(int array[],int size){
    int temp;
    for (int i = 0 ;i<size-1;i++){
        for(int j =0;j<size-i-1;j++){
            if (array[j]>array[j+1]){
                temp = array[j];
                array[j]=array[j+1];
                array[j+1]=temp;
            } 
        }
    }
}

 int main(){
    int numbers[] ={10,9,4,1,3,2,6,5,7,11,20,18,17,15,13,12,14,16,13};
    int size = sizeof(numbers)/sizeof(int);
    bubble_sort(numbers,size);
    for (int number:numbers){
        std::cout<<number<<"\n";
    }
    
    return 0;


 }
